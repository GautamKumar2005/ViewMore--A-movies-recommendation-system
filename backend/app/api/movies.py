from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_optional_user
from app.models.models import Rating, User, WatchHistory, Watchlist
from app.schemas.schemas import MovieDetail, MovieSummary, RecommendedMovie
from app.services.recommender import recommender_service
from app.services.tmdb import tmdb_service

router = APIRouter(prefix="/api/movies", tags=["movies"])


@router.get("/trending", response_model=List[MovieSummary])
async def get_trending(
    media_type: str = Query("all", pattern="^(all|movie|tv)$"),
    limit: int = Query(20, ge=1, le=40),
    db: Session = Depends(get_db),
):
    return await tmdb_service.get_trending(db, media_type=media_type, limit=limit)


@router.get("/popular", response_model=List[MovieSummary])
async def get_popular(
    media_type: str = Query("movie", pattern="^(movie|tv)$"),
    limit: int = Query(20, ge=1, le=40),
    db: Session = Depends(get_db),
):
    return await tmdb_service.get_popular(db, media_type=media_type, limit=limit)


@router.get("/top-rated", response_model=List[MovieSummary])
async def get_top_rated(
    media_type: str = Query("movie", pattern="^(movie|tv)$"),
    limit: int = Query(20, ge=1, le=40),
    db: Session = Depends(get_db),
):
    return await tmdb_service.get_top_rated(db, media_type=media_type, limit=limit)


@router.get("/genre/{genre_name}", response_model=List[MovieSummary])
async def get_by_genre(
    genre_name: str,
    limit: int = Query(20, ge=1, le=40),
    db: Session = Depends(get_db),
):
    return await tmdb_service.get_by_genre(db, genre_name=genre_name, limit=limit)


@router.get("/search", response_model=List[MovieSummary])
async def search_movies(
    q: str = Query(..., min_length=1, max_length=120),
    limit: int = Query(20, ge=1, le=40),
    db: Session = Depends(get_db),
):
    return await tmdb_service.search(db, query=q, limit=limit)


@router.get("/{movie_id}", response_model=MovieDetail)
async def get_movie_detail(
    movie_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    movie = await tmdb_service.get_movie_details(db, movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie or TV show not found")

    in_watchlist = False
    user_rating = None
    watch_progress = None

    if current_user:
        in_watchlist = (
            db.query(Watchlist)
            .filter(Watchlist.user_id == current_user.id, Watchlist.movie_id == movie.id)
            .first()
            is not None
        )
        rating_obj = (
            db.query(Rating)
            .filter(Rating.user_id == current_user.id, Rating.movie_id == movie.id)
            .first()
        )
        if rating_obj:
            user_rating = rating_obj.rating
        wh_obj = (
            db.query(WatchHistory)
            .filter(WatchHistory.user_id == current_user.id, WatchHistory.movie_id == movie.id)
            .first()
        )
        if wh_obj:
            watch_progress = wh_obj.progress

    return MovieDetail(
        id=movie.id,
        tmdb_id=movie.tmdb_id,
        title=movie.title,
        overview=movie.overview,
        poster_path=movie.poster_path,
        backdrop_path=movie.backdrop_path,
        release_date=movie.release_date,
        media_type=movie.media_type,
        genres=movie.genres or [],
        popularity=movie.popularity,
        vote_average=movie.vote_average,
        keywords=movie.keywords or [],
        cast_names=movie.cast_names or [],
        director=movie.director,
        runtime=movie.runtime,
        in_watchlist=in_watchlist,
        user_rating=user_rating,
        watch_progress=watch_progress,
    )


@router.get("/{movie_id}/similar", response_model=List[RecommendedMovie])
async def get_similar_movies(
    movie_id: int,
    limit: int = Query(12, ge=1, le=30),
    db: Session = Depends(get_db),
):
    tmdb_service.ensure_fallback_seeded(db)
    similar = recommender_service.recommend_similar_to_movie(db, movie_id=movie_id, top_k=limit)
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
            explanation=reason,
            strategy="content_based_tfidf",
        )
        for m, score, reason in similar
    ]
