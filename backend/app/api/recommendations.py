from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user
from app.models.models import Movie, User, WatchHistory
from app.schemas.schemas import RecommendationConfig, RecommendedMovie
from app.services.recommender import recommender_service
from app.services.tmdb import tmdb_service

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


@router.get("/for-you", response_model=List[RecommendedMovie])
def get_recommendations_for_you(
    limit: int = Query(16, ge=1, le=40),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    tmdb_service.ensure_fallback_seeded(db)
    recs = recommender_service.recommend_for_user(
        db, user_id=current_user.id if current_user else None, top_k=limit
    )
    return [
        RecommendedMovie(
            id=r["movie"].id,
            tmdb_id=r["movie"].tmdb_id,
            title=r["movie"].title,
            overview=r["movie"].overview,
            poster_path=r["movie"].poster_path,
            backdrop_path=r["movie"].backdrop_path,
            release_date=r["movie"].release_date,
            media_type=r["movie"].media_type,
            genres=r["movie"].genres or [],
            popularity=r["movie"].popularity,
            vote_average=r["movie"].vote_average,
            score=r["score"],
            cf_score=r["cf_score"],
            content_score=r["content_score"],
            popularity_score=r["popularity_score"],
            explanation=r["explanation"],
            strategy=r["strategy"],
        )
        for r in recs
    ]


@router.get("/because-you-watched", response_model=List[RecommendedMovie])
def get_because_you_watched(
    limit: int = Query(12, ge=1, le=30),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    tmdb_service.ensure_fallback_seeded(db)
    anchor_movie: Optional[Movie] = None

    if current_user:
        latest_watch = (
            db.query(WatchHistory)
            .filter(WatchHistory.user_id == current_user.id)
            .order_by(WatchHistory.watched_at.desc())
            .first()
        )
        if latest_watch:
            anchor_movie = db.query(Movie).filter(Movie.id == latest_watch.movie_id).first()

    if not anchor_movie:
        anchor_movie = db.query(Movie).order_by(Movie.popularity.desc()).first()

    if not anchor_movie:
        return []

    similar = recommender_service.recommend_similar_to_movie(db, movie_id=anchor_movie.id, top_k=limit)
    return [
        RecommendedMovie(
            id=m.id,
            tmdb_id=m.tmdb_id,
            title=m.title,
            overview=m.overview,
            poster_path=m.poster_path,
            backdrop_path=m.backdrop_path,
            release_date=m.release_date,
            media_type=m.media_type,
            genres=m.genres or [],
            popularity=m.popularity,
            vote_average=m.vote_average,
            score=score,
            cf_score=0.0,
            content_score=score,
            popularity_score=0.0,
            explanation=f"Because you watched {anchor_movie.title}",
            strategy="content_based_because_watched",
        )
        for m, score, _ in similar
    ]


@router.get("/config", response_model=RecommendationConfig)
def get_recommendation_config():
    w = recommender_service.weights
    return RecommendationConfig(
        weight_cf=round(w.cf, 4),
        weight_content=round(w.content, 4),
        weight_popularity=round(w.popularity, 4),
    )


@router.put("/config", response_model=RecommendationConfig)
def update_recommendation_config(
    payload: RecommendationConfig,
    current_user: User = Depends(get_current_user),
):
    try:
        w = recommender_service.update_weights(
            cf=payload.weight_cf,
            content=payload.weight_content,
            popularity=payload.weight_popularity,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return RecommendationConfig(
        weight_cf=round(w.cf, 4),
        weight_content=round(w.content, 4),
        weight_popularity=round(w.popularity, 4),
    )
