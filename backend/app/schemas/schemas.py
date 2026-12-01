from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------- Auth ----------
class UserRegister(BaseModel):
    username: str = Field(..., min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class NeonAuthSyncRequest(BaseModel):
    neon_auth_id: str
    email: EmailStr
    name: Optional[str] = None
    profile_image: Optional[str] = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    profile_image: Optional[str] = None
    created_at: datetime
    onboarding_completed: bool = False
    preferred_genres: List[str] = []


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserProfileUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=2, max_length=80)
    profile_image: Optional[str] = None


# ---------- Preferences / Onboarding ----------
class PreferencesUpdate(BaseModel):
    preferred_genres: List[str] = Field(default_factory=list)
    preferred_movie_ids: List[int] = Field(default_factory=list)
    onboarding_completed: bool = True


class PreferencesResponse(BaseModel):
    preferred_genres: List[str]
    preferred_movie_ids: List[int]
    onboarding_completed: bool


# ---------- Movies & TV ----------
class MovieSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tmdb_id: int
    title: str
    overview: Optional[str] = None
    poster_path: Optional[str] = None
    backdrop_path: Optional[str] = None
    release_date: Optional[str] = None
    media_type: str = "movie"
    genres: List[str] = Field(default_factory=list)
    popularity: float = 0.0
    vote_average: float = 0.0


class MovieDetail(MovieSummary):
    keywords: List[str] = Field(default_factory=list)
    cast_names: List[str] = Field(default_factory=list)
    director: Optional[str] = None
    runtime: Optional[int] = None
    in_watchlist: bool = False
    user_rating: Optional[float] = None
    watch_progress: Optional[float] = None


class RecommendedMovie(MovieSummary):
    score: float
    cf_score: float = 0.0
    content_score: float = 0.0
    popularity_score: float = 0.0
    explanation: str
    strategy: str


class RecommendationConfig(BaseModel):
    weight_cf: float = Field(0.40, ge=0.0, le=1.0)
    weight_content: float = Field(0.40, ge=0.0, le=1.0)
    weight_popularity: float = Field(0.20, ge=0.0, le=1.0)


# ---------- Interactions / Ratings / History / Watchlist ----------
class RatingCreate(BaseModel):
    movie_id: int
    rating: float = Field(..., ge=0.5, le=5.0)


class WatchHistoryCreate(BaseModel):
    movie_id: int
    progress: float = Field(..., ge=0.0, le=100.0)
    duration: int = Field(0, ge=0)


class WatchlistToggle(BaseModel):
    movie_id: int


class InteractionCreate(BaseModel):
    movie_id: int
    event_type: str = Field(..., pattern="^(view|play|like|dislike|watchlist_add|rating)$")
    event_weight: Optional[float] = None


class WatchHistoryItem(BaseModel):
    movie: MovieSummary
    progress: float
    duration: int
    watched_at: datetime
