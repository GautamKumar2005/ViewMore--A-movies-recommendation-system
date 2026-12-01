from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import (
    Interaction,
    Movie,
    Rating,
    User,
    UserPreference,
    WatchHistory,
    Watchlist,
)
from app.schemas.schemas import (
    InteractionCreate,
    MovieSummary,
    PreferencesResponse,
    PreferencesUpdate,
    RatingCreate,
    UserProfileUpdate,
    UserResponse,
    WatchHistoryCreate,
    WatchHistoryItem,
    WatchlistToggle,
)
from app.services.recommender import EVENT_WEIGHTS

router = APIRouter(prefix="/api/user", tags=["user"])


@router.get("/preferences", response_model=PreferencesResponse)
def get_preferences(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    prefs = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not prefs:
        return PreferencesResponse(preferred_genres=[], preferred_movie_ids=[], onboarding_completed=False)
    return PreferencesResponse(
        preferred_genres=prefs.preferred_genres or [],
        preferred_movie_ids=prefs.preferred_movie_ids or [],
        onboarding_completed=prefs.onboarding_completed,
    )


@router.put("/preferences", response_model=PreferencesResponse)
def update_preferences(
    payload: PreferencesUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    prefs = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not prefs:
        prefs = UserPreference(user_id=current_user.id)
        db.add(prefs)

    prefs.preferred_genres = payload.preferred_genres
    prefs.preferred_movie_ids = payload.preferred_movie_ids
    prefs.onboarding_completed = payload.onboarding_completed

    # Record onboarding movie selections as positive interactions
    for mid in payload.preferred_movie_ids:
        exists = (
            db.query(Interaction)
            .filter(
                Interaction.user_id == current_user.id,
                Interaction.movie_id == mid,
                Interaction.event_type == "like",
            )
            .first()
        )
        if not exists and db.query(Movie).filter(Movie.id == mid).first():
            db.add(
                Interaction(
                    user_id=current_user.id,
                    movie_id=mid,
                    event_type="like",
                    event_weight=EVENT_WEIGHTS["like"],
                )
            )

    db.commit()
    db.refresh(prefs)
    return PreferencesResponse(
        preferred_genres=prefs.preferred_genres or [],
        preferred_movie_ids=prefs.preferred_movie_ids or [],
        onboarding_completed=prefs.onboarding_completed,
    )


@router.put("/profile", response_model=UserResponse)
def update_profile(
    payload: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.username and payload.username != current_user.username:
        if db.query(User).filter(User.username == payload.username).first():
            raise HTTPException(status_code=400, detail="Username already taken")
        current_user.username = payload.username
    if payload.profile_image is not None:
        current_user.profile_image = payload.profile_image
    db.commit()
    db.refresh(current_user)
    prefs = current_user.preferences
    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        profile_image=current_user.profile_image,
        created_at=current_user.created_at,
        onboarding_completed=prefs.onboarding_completed if prefs else False,
        preferred_genres=prefs.preferred_genres if prefs else [],
    )


@router.get("/watchlist", response_model=List[MovieSummary])
def get_watchlist(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entries = (
        db.query(Watchlist)
        .filter(Watchlist.user_id == current_user.id)
        .order_by(Watchlist.created_at.desc())
        .all()
    )
    return [entry.movie for entry in entries if entry.movie]


@router.post("/watchlist")
def toggle_watchlist(
    payload: WatchlistToggle,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    movie = db.query(Movie).filter(Movie.id == payload.movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    existing = (
        db.query(Watchlist)
        .filter(Watchlist.user_id == current_user.id, Watchlist.movie_id == payload.movie_id)
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
        return {"in_watchlist": False, "movie_id": payload.movie_id}

    db.add(Watchlist(user_id=current_user.id, movie_id=payload.movie_id))
    db.add(
        Interaction(
            user_id=current_user.id,
            movie_id=payload.movie_id,
            event_type="watchlist_add",
            event_weight=EVENT_WEIGHTS["watchlist_add"],
        )
    )
    db.commit()
    return {"in_watchlist": True, "movie_id": payload.movie_id}


@router.get("/continue-watching", response_model=List[WatchHistoryItem])
def get_continue_watching(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items = (
        db.query(WatchHistory)
        .filter(WatchHistory.user_id == current_user.id)
        .order_by(WatchHistory.watched_at.desc())
        .limit(20)
        .all()
    )
    return [
        WatchHistoryItem(
            movie=item.movie,
            progress=item.progress,
            duration=item.duration,
            watched_at=item.watched_at,
        )
        for item in items
        if item.movie
    ]


@router.post("/watch-history")
def record_watch_history(
    payload: WatchHistoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    movie = db.query(Movie).filter(Movie.id == payload.movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    entry = (
        db.query(WatchHistory)
        .filter(WatchHistory.user_id == current_user.id, WatchHistory.movie_id == payload.movie_id)
        .first()
    )
    if entry:
        entry.progress = payload.progress
        entry.duration = payload.duration
        entry.watched_at = datetime.now(timezone.utc)
    else:
        entry = WatchHistory(
            user_id=current_user.id,
            movie_id=payload.movie_id,
            progress=payload.progress,
            duration=payload.duration,
        )
        db.add(entry)

    db.add(
        Interaction(
            user_id=current_user.id,
            movie_id=payload.movie_id,
            event_type="play",
            event_weight=EVENT_WEIGHTS["play"] * max(0.3, payload.progress / 100.0),
        )
    )
    db.commit()
    return {"status": "recorded", "movie_id": payload.movie_id, "progress": payload.progress}


@router.post("/ratings")
def rate_movie(
    payload: RatingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    movie = db.query(Movie).filter(Movie.id == payload.movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    rating_obj = (
        db.query(Rating)
        .filter(Rating.user_id == current_user.id, Rating.movie_id == payload.movie_id)
        .first()
    )
    if rating_obj:
        rating_obj.rating = payload.rating
    else:
        rating_obj = Rating(user_id=current_user.id, movie_id=payload.movie_id, rating=payload.rating)
        db.add(rating_obj)

    db.add(
        Interaction(
            user_id=current_user.id,
            movie_id=payload.movie_id,
            event_type="rating",
            event_weight=(payload.rating - 2.5) * 1.5,
        )
    )
    db.commit()
    return {"status": "rated", "movie_id": payload.movie_id, "rating": payload.rating}


@router.post("/interactions")
def log_interaction(
    payload: InteractionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    movie = db.query(Movie).filter(Movie.id == payload.movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    weight = payload.event_weight if payload.event_weight is not None else EVENT_WEIGHTS.get(payload.event_type, 1.0)
    db.add(
        Interaction(
            user_id=current_user.id,
            movie_id=payload.movie_id,
            event_type=payload.event_type,
            event_weight=weight,
        )
    )
    db.commit()
    return {"status": "logged", "event_type": payload.event_type, "event_weight": weight}
