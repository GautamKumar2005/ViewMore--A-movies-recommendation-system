from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import joblib
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.models import (
    Interaction,
    Movie,
    Rating,
    UserPreference,
    WatchHistory,
    Watchlist,
)

settings = get_settings()

EVENT_WEIGHTS: Dict[str, float] = {
    "view": 0.5,
    "play": 2.0,
    "watchlist_add": 2.5,
    "like": 3.5,
    "dislike": -3.0,
    "rating": 1.0,
}


@dataclass
class HybridWeights:
    cf: float = settings.REC_WEIGHT_CF
    content: float = settings.REC_WEIGHT_CONTENT
    popularity: float = settings.REC_WEIGHT_POPULARITY


def _min_max_normalize(scores: np.ndarray) -> np.ndarray:
    if len(scores) == 0:
        return scores
    min_v = float(np.min(scores))
    max_v = float(np.max(scores))
    if max_v - min_v < 1e-9:
        return np.zeros_like(scores, dtype=float)
    return (scores - min_v) / (max_v - min_v)


def _build_movie_soup(movie: Movie) -> str:
    genres = " ".join((movie.genres or []) * 3)
    keywords = " ".join((movie.keywords or []) * 2)
    cast = " ".join((movie.cast_names or [])[:5])
    director = f"{movie.director} {movie.director}" if movie.director else ""
    overview = movie.overview or ""
    return f"{movie.title} {genres} {keywords} {cast} {director} {overview}".strip()


class HybridRecommender:
    def __init__(self) -> None:
        self.weights = HybridWeights()
        self._ml_artifacts_loaded = False
        self._ml_item_sim: Optional[np.ndarray] = None
        self._ml_movie_to_idx: Dict[int, int] = {}
        self._cached_movie_ids: Optional[Tuple[int, ...]] = None
        self._cached_sim_matrix: Optional[np.ndarray] = None
        self._load_ml_artifacts()

    def _load_ml_artifacts(self) -> None:
        artifacts_dir = Path(settings.ML_ARTIFACTS_DIR)
        sim_path = artifacts_dir / "ml_item_sim.joblib"
        idx_path = artifacts_dir / "ml_movie_to_idx.joblib"
        if sim_path.exists() and idx_path.exists():
            try:
                self._ml_item_sim = joblib.load(sim_path)
                self._ml_movie_to_idx = joblib.load(idx_path)
                self._ml_artifacts_loaded = True
            except Exception:
                self._ml_artifacts_loaded = False

    def update_weights(self, cf: float, content: float, popularity: float) -> HybridWeights:
        total = cf + content + popularity
        if total <= 0:
            raise ValueError("Weights must sum to a positive number")
        self.weights = HybridWeights(cf=cf / total, content=content / total, popularity=popularity / total)
        return self.weights

    def _compute_content_matrix(self, movies: List[Movie]) -> np.ndarray:
        if not movies:
            return np.array([])
        movie_ids_key = tuple(m.id for m in movies)
        if self._cached_movie_ids == movie_ids_key and self._cached_sim_matrix is not None:
            return self._cached_sim_matrix
        corpus = [_build_movie_soup(m) for m in movies]
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
        tfidf_matrix = vectorizer.fit_transform(corpus)
        sim_matrix = cosine_similarity(tfidf_matrix)
        self._cached_movie_ids = movie_ids_key
        self._cached_sim_matrix = sim_matrix
        return sim_matrix

    def recommend_similar_to_movie(
        self, db: Session, movie_id: int, top_k: int = 12
    ) -> List[Tuple[Movie, float, str]]:
        movies = db.query(Movie).all()
        if not movies:
            return []

        idx_by_id = {m.id: i for i, m in enumerate(movies)}
        if movie_id not in idx_by_id:
            return []

        target_idx = idx_by_id[movie_id]
        target_movie = movies[target_idx]
        sim_matrix = self._compute_content_matrix(movies)
        sim_scores = sim_matrix[target_idx]

        ranked = sorted(
            [(i, float(sim_scores[i])) for i in range(len(movies)) if i != target_idx],
            key=lambda x: x[1],
            reverse=True,
        )[:top_k]

        results: List[Tuple[Movie, float, str]] = []
        target_genres = set(target_movie.genres or [])
        for i, score in ranked:
            cand = movies[i]
            shared_genres = list(target_genres.intersection(set(cand.genres or [])))
            if shared_genres:
                reason = f"Similar to {target_movie.title} ({', '.join(shared_genres[:2])})"
            elif target_movie.director and cand.director == target_movie.director:
                reason = f"Directed by {target_movie.director}, like {target_movie.title}"
            else:
                reason = f"Similar themes & metadata to {target_movie.title}"
            results.append((cand, round(score, 4), reason))
        return results

    def _get_user_interaction_vector(
        self, db: Session, user_id: int, movies_by_id: Dict[int, Movie], movie_ids: List[int]
    ) -> Tuple[np.ndarray, int, Optional[Movie]]:
        id_to_col = {mid: i for i, mid in enumerate(movie_ids)}
        vec = np.zeros(len(movie_ids), dtype=float)
        positive_count = 0
        anchor_movie: Optional[Movie] = None
        best_anchor_score = -1.0

        # Explicit ratings (centered around 3.0)
        for r in db.query(Rating).filter(Rating.user_id == user_id).all():
            col = id_to_col.get(r.movie_id)
            if col is not None:
                signal = (r.rating - 2.5) * 1.5
                vec[col] += signal
                if r.rating >= 3.5:
                    positive_count += 1
                    if signal > best_anchor_score:
                        best_anchor_score = signal
                        anchor_movie = movies_by_id.get(r.movie_id)

        # Implicit interactions
        for inter in db.query(Interaction).filter(Interaction.user_id == user_id).all():
            col = id_to_col.get(inter.movie_id)
            if col is not None:
                vec[col] += inter.event_weight
                if inter.event_weight > 0:
                    positive_count += 1

        # Watch history (weighted by completion progress)
        for wh in db.query(WatchHistory).filter(WatchHistory.user_id == user_id).all():
            col = id_to_col.get(wh.movie_id)
            if col is not None:
                signal = 1.0 + (wh.progress / 100.0) * 2.5
                vec[col] += signal
                positive_count += 1
                if signal > best_anchor_score:
                    best_anchor_score = signal
                    anchor_movie = movies_by_id.get(wh.movie_id)

        # Watchlist
        for wl in db.query(Watchlist).filter(Watchlist.user_id == user_id).all():
            col = id_to_col.get(wl.movie_id)
            if col is not None:
                vec[col] += 2.0
                positive_count += 1

        return vec, positive_count, anchor_movie

    def _compute_collaborative_scores(
        self, db: Session, user_id: int, movies: List[Movie], user_vec: np.ndarray
    ) -> np.ndarray:
        n_movies = len(movies)
        if n_movies == 0 or np.all(user_vec == 0):
            return np.zeros(n_movies, dtype=float)

        movie_ids = [m.id for m in movies]
        id_to_col = {mid: i for i, mid in enumerate(movie_ids)}

        # Build Viewmore user-item matrix across all users with interactions
        user_rows: Dict[int, np.ndarray] = {user_id: user_vec.copy()}
        for r in db.query(Rating).all():
            if r.user_id not in user_rows:
                user_rows[r.user_id] = np.zeros(n_movies, dtype=float)
            if r.movie_id in id_to_col:
                user_rows[r.user_id][id_to_col[r.movie_id]] += (r.rating - 2.5) * 1.5
        for inter in db.query(Interaction).all():
            if inter.user_id not in user_rows:
                user_rows[inter.user_id] = np.zeros(n_movies, dtype=float)
            if inter.movie_id in id_to_col:
                user_rows[inter.user_id][id_to_col[inter.movie_id]] += inter.event_weight

        uid_list = list(user_rows.keys())
        mat = np.vstack([user_rows[uid] for uid in uid_list])
        target_row_idx = uid_list.index(user_id)

        # 1. User-based CF
        user_cf_scores = np.zeros(n_movies, dtype=float)
        if mat.shape[0] > 1:
            user_sims = cosine_similarity(mat[target_row_idx : target_row_idx + 1], mat)[0]
            user_sims[target_row_idx] = 0.0
            denom = float(np.sum(np.abs(user_sims)))
            if denom > 1e-6:
                user_cf_scores = (user_sims @ mat) / denom

        # 2. Item-based CF
        item_cf_scores = np.zeros(n_movies, dtype=float)
        if mat.shape[0] > 1:
            item_sims = cosine_similarity(mat.T)
            np.fill_diagonal(item_sims, 0.0)
            item_cf_scores = item_sims @ user_vec

        # 3. Matrix Factorization (SVD) on interaction matrix
        svd_scores = np.zeros(n_movies, dtype=float)
        if min(mat.shape) >= 3:
            k = min(8, min(mat.shape) - 1)
            svd = TruncatedSVD(n_components=k, random_state=42)
            u_factors = svd.fit_transform(mat)
            reconstructed = u_factors[target_row_idx] @ svd.components_
            svd_scores = reconstructed

        # 4. Blend with MovieLens 1M pretrained item similarity if mapped
        ml_scores = np.zeros(n_movies, dtype=float)
        if self._ml_artifacts_loaded and self._ml_item_sim is not None:
            for j, m in enumerate(movies):
                if m.movielens_id and m.movielens_id in self._ml_movie_to_idx:
                    ml_j = self._ml_movie_to_idx[m.movielens_id]
                    for i, u_val in enumerate(user_vec):
                        if u_val > 0 and movies[i].movielens_id in self._ml_movie_to_idx:
                            ml_i = self._ml_movie_to_idx[movies[i].movielens_id]
                            ml_scores[j] += u_val * float(self._ml_item_sim[ml_j, ml_i])

        combined_cf = 0.35 * user_cf_scores + 0.35 * item_cf_scores + 0.20 * svd_scores + 0.10 * ml_scores
        return _min_max_normalize(combined_cf)

    def recommend_for_user(
        self,
        db: Session,
        user_id: Optional[int],
        top_k: int = 16,
    ) -> List[Dict]:
        movies = db.query(Movie).all()
        if not movies:
            return []

        movie_ids = [m.id for m in movies]
        pop_raw = np.array(
            [0.6 * (m.popularity or 0.0) + 15.0 * (m.vote_average or 0.0) for m in movies],
            dtype=float,
        )
        pop_norm = _min_max_normalize(pop_raw)

        # Anonymous / unauthenticated user -> trending & popular
        if user_id is None:
            ranked = np.argsort(-pop_norm)[:top_k]
            return [
                {
                    "movie": movies[i],
                    "score": round(float(pop_norm[i]), 4),
                    "cf_score": 0.0,
                    "content_score": 0.0,
                    "popularity_score": round(float(pop_norm[i]), 4),
                    "explanation": "Trending & top-rated on Viewmore",
                    "strategy": "popular_trending",
                }
                for i in ranked
            ]

        movies_by_id = {m.id: m for m in movies}
        user_vec, positive_count, anchor_movie = self._get_user_interaction_vector(
            db, user_id, movies_by_id, movie_ids
        )
        prefs = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        preferred_genres = set(prefs.preferred_genres or []) if prefs else set()
        preferred_movie_ids = set(prefs.preferred_movie_ids or []) if prefs else set()

        # Content-based profile from interacted movies + onboarding preferred movies + genres
        sim_matrix = self._compute_content_matrix(movies)
        content_raw = np.zeros(len(movies), dtype=float)
        id_to_col = {mid: i for i, mid in enumerate(movie_ids)}

        # Add onboarding preferred movies into content signal
        profile_vec = user_vec.copy()
        for pmid in preferred_movie_ids:
            col = id_to_col.get(pmid)
            if col is not None and profile_vec[col] == 0:
                profile_vec[col] = 2.0

        if np.any(profile_vec > 0):
            pos_weights = np.maximum(profile_vec, 0.0)
            content_raw = sim_matrix @ pos_weights
            if np.sum(pos_weights) > 0:
                content_raw = content_raw / np.sum(pos_weights)

        # Boost by preferred genres
        if preferred_genres:
            for i, m in enumerate(movies):
                overlap = len(preferred_genres.intersection(set(m.genres or [])))
                if overlap > 0:
                    content_raw[i] += 0.25 * overlap

        content_norm = _min_max_normalize(content_raw)
        cf_norm = self._compute_collaborative_scores(db, user_id, movies, user_vec)

        # Cold-start transition: smoothly ramp CF weight as user interactions grow
        cold_start_alpha = min(1.0, positive_count / 6.0)
        eff_cf_w = self.weights.cf * cold_start_alpha
        eff_content_w = self.weights.content + self.weights.cf * (1.0 - cold_start_alpha) * 0.6
        eff_pop_w = self.weights.popularity + self.weights.cf * (1.0 - cold_start_alpha) * 0.4

        final_scores = eff_cf_w * cf_norm + eff_content_w * content_norm + eff_pop_w * pop_norm

        # Penalize already-watched / disliked items slightly so fresh recommendations surface
        interacted_mask = user_vec != 0
        final_scores = np.where(interacted_mask, final_scores * 0.45, final_scores)

        ranked_indices = np.argsort(-final_scores)[:top_k]

        results: List[Dict] = []
        for idx in ranked_indices:
            movie = movies[idx]
            cf_s = float(cf_norm[idx])
            cnt_s = float(content_norm[idx])
            pop_s = float(pop_norm[idx])

            if positive_count < 3:
                strategy = "cold_start"
                matching_genres = list(preferred_genres.intersection(set(movie.genres or [])))
                if matching_genres:
                    explanation = f"Based on your preferred genres: {', '.join(matching_genres[:2])}"
                elif preferred_movie_ids:
                    explanation = "Selected from your onboarding movie picks"
                else:
                    explanation = "Popular & trending while we learn your taste"
            else:
                strategy = "hybrid"
                if cnt_s >= cf_s and anchor_movie is not None:
                    explanation = f"Recommended because you watched {anchor_movie.title}"
                elif cf_s > cnt_s and cf_s > 0.25:
                    explanation = "Popular among users with similar interests"
                elif preferred_genres and preferred_genres.intersection(set(movie.genres or [])):
                    mg = list(preferred_genres.intersection(set(movie.genres or [])))
                    explanation = f"Similar to your favourite {mg[0]} titles"
                else:
                    explanation = "Top-rated match for your viewing profile"

            results.append(
                {
                    "movie": movie,
                    "score": round(float(final_scores[idx]), 4),
                    "cf_score": round(cf_s, 4),
                    "content_score": round(cnt_s, 4),
                    "popularity_score": round(pop_s, 4),
                    "explanation": explanation,
                    "strategy": strategy,
                }
            )
        return results


recommender_service = HybridRecommender()
