"""
MovieLens 1M Data Preprocessing & Collaborative Filtering Training Pipeline.

Downloads and extracts MovieLens 1M (https://files.grouplens.org/datasets/movielens/ml-1m.zip),
cleans ratings and movie metadata, keeps MovieLens research users strictly separate
from Viewmore application users, trains SVD & Item-Based CF models, and persists
artifacts using Joblib.
"""

import argparse
import os
import zipfile
from pathlib import Path
from typing import Dict, Tuple

import httpx
import joblib
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics import root_mean_squared_error
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import train_test_split

MOVIELENS_1M_URL = "https://files.grouplens.org/datasets/movielens/ml-1m.zip"

# Verified sample mapping from MovieLens MovieID -> TMDB ID (never assume ML ID == TMDB ID)
VERIFIED_ML_TO_TMDB: Dict[int, int] = {
    1: 862,       # Toy Story
    260: 11,      # Star Wars: Episode IV
    318: 278,     # The Shawshank Redemption
    356: 13,      # Forrest Gump
    527: 424,     # Schindler's List
    593: 274,     # The Silence of the Lambs
    858: 238,     # The Godfather
    1196: 1891,   # The Empire Strikes Back
    1210: 1892,   # Return of the Jedi
    2571: 603,    # The Matrix
    2959: 550,    # Fight Club
    4993: 120,    # The Lord of the Rings: The Fellowship of the Ring
    58559: 155,   # The Dark Knight
    79132: 27205, # Inception
    104841: 49047,# Gravity
    109487: 157336,# Interstellar
    122882: 76341,# Mad Max: Fury Road
    134130: 286217,# The Martian
    164179: 329865,# Arrival
    176371: 335984,# Blade Runner 2049
    202439: 496243,# Parasite
}


def download_movielens_1m(data_dir: Path) -> Path:
    data_dir.mkdir(parents=True, exist_ok=True)
    extract_dir = data_dir / "ml-1m"
    if (extract_dir / "ratings.dat").exists() and (extract_dir / "movies.dat").exists():
        return extract_dir

    zip_path = data_dir / "ml-1m.zip"
    if not zip_path.exists():
        print(f"Downloading MovieLens 1M from {MOVIELENS_1M_URL}...")
        with httpx.stream("GET", MOVIELENS_1M_URL, timeout=120.0, follow_redirects=True) as resp:
            resp.raise_for_status()
            with open(zip_path, "wb") as f:
                for chunk in resp.iter_bytes(chunk_size=65536):
                    f.write(chunk)

    print(f"Extracting {zip_path}...")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(data_dir)
    return extract_dir


def load_and_clean_movielens(extract_dir: Path) -> Tuple[pd.DataFrame, pd.DataFrame]:
    ratings = pd.read_csv(
        extract_dir / "ratings.dat",
        sep="::",
        engine="python",
        names=["ml_user_id", "ml_movie_id", "rating", "timestamp"],
        encoding="latin-1",
    )
    movies = pd.read_csv(
        extract_dir / "movies.dat",
        sep="::",
        engine="python",
        names=["ml_movie_id", "title", "genres"],
        encoding="latin-1",
    )
    ratings = ratings.dropna().drop_duplicates(subset=["ml_user_id", "ml_movie_id"])
    movies["genres_list"] = movies["genres"].fillna("").apply(lambda g: g.split("|") if g else [])
    movies["tmdb_id"] = movies["ml_movie_id"].map(VERIFIED_ML_TO_TMDB)
    return ratings, movies


def train_collaborative_models(
    ratings: pd.DataFrame,
    movies: pd.DataFrame,
    artifacts_dir: Path,
    n_components: int = 50,
) -> Dict[str, float]:
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    train_df, val_df = train_test_split(ratings, test_size=0.15, random_state=42)

    user_ids = sorted(train_df["ml_user_id"].unique())
    movie_ids = sorted(train_df["ml_movie_id"].unique())
    user_to_idx = {uid: i for i, uid in enumerate(user_ids)}
    movie_to_idx = {mid: i for i, mid in enumerate(movie_ids)}

    user_means = train_df.groupby("ml_user_id")["rating"].mean().to_dict()
    global_mean = float(train_df["rating"].mean())

    centered_ratings = train_df.apply(
        lambda r: r["rating"] - user_means.get(r["ml_user_id"], global_mean),
        axis=1,
    ).values

    rows = train_df["ml_user_id"].map(user_to_idx).values
    cols = train_df["ml_movie_id"].map(movie_to_idx).values

    matrix = csr_matrix((centered_ratings, (rows, cols)), shape=(len(user_ids), len(movie_ids)))

    k = min(n_components, min(matrix.shape) - 1)
    svd = TruncatedSVD(n_components=k, random_state=42)
    user_factors = svd.fit_transform(matrix)
    item_factors = svd.components_.T  # shape: (n_movies, k)

    # Evaluate RMSE on validation split
    preds = []
    actuals = []
    for row in val_df.itertuples(index=False):
        u_idx = user_to_idx.get(row.ml_user_id)
        m_idx = movie_to_idx.get(row.ml_movie_id)
        base = user_means.get(row.ml_user_id, global_mean)
        if u_idx is not None and m_idx is not None:
            pred = base + float(np.dot(user_factors[u_idx], item_factors[m_idx]))
        else:
            pred = base
        preds.append(float(np.clip(pred, 1.0, 5.0)))
        actuals.append(float(row.rating))

    val_rmse = float(root_mean_squared_error(actuals, preds))
    print(f"MovieLens 1M SVD Validation RMSE: {val_rmse:.4f}")

    # Item-based CF similarity in latent/rating space for fast lookup
    item_sim_matrix = cosine_similarity(item_factors)

    joblib.dump(svd, artifacts_dir / "ml_svd_model.joblib")
    joblib.dump(item_factors, artifacts_dir / "ml_item_factors.joblib")
    joblib.dump(item_sim_matrix, artifacts_dir / "ml_item_sim.joblib")
    joblib.dump(movie_to_idx, artifacts_dir / "ml_movie_to_idx.joblib")
    joblib.dump(VERIFIED_ML_TO_TMDB, artifacts_dir / "ml_to_tmdb.joblib")
    joblib.dump(
        {"val_rmse": val_rmse, "n_users": len(user_ids), "n_movies": len(movie_ids), "n_ratings": len(ratings)},
        artifacts_dir / "ml_metrics.joblib",
    )
    movies[["ml_movie_id", "title", "genres", "tmdb_id"]].to_parquet(
        artifacts_dir / "ml_movies_cleaned.parquet", index=False
    )

    return {"val_rmse": val_rmse, "n_users": len(user_ids), "n_movies": len(movie_ids)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Train Viewmore MovieLens 1M CF models")
    parser.add_argument("--data-dir", type=str, default=str(Path(__file__).resolve().parent / "data"))
    parser.add_argument("--artifacts-dir", type=str, default=str(Path(__file__).resolve().parent / "artifacts"))
    parser.add_argument("--n-components", type=int, default=50)
    args = parser.parse_args()

    extract_dir = download_movielens_1m(Path(args.data_dir))
    ratings, movies = load_and_clean_movielens(extract_dir)
    metrics = train_collaborative_models(ratings, movies, Path(args.artifacts_dir), args.n_components)
    print("Training complete:", metrics)


if __name__ == "__main__":
    main()
