export interface MovieSummary {
  id: number;
  tmdb_id: number;
  title: string;
  overview?: string | null;
  poster_path?: string | null;
  backdrop_path?: string | null;
  release_date?: string | null;
  media_type: "movie" | "tv" | string;
  genres: string[];
  popularity: number;
  vote_average: number;
}

export interface MovieDetail extends MovieSummary {
  keywords: string[];
  cast_names: string[];
  director?: string | null;
  runtime?: number | null;
  in_watchlist: boolean;
  user_rating?: number | null;
  watch_progress?: number | null;
}

export interface RecommendedMovie extends MovieSummary {
  score: number;
  cf_score: number;
  content_score: number;
  popularity_score: number;
  explanation: string;
  strategy: string;
}

export interface WatchHistoryItem {
  movie: MovieSummary;
  progress: number;
  duration: number;
  watched_at: string;
}

export interface UserProfile {
  id: number;
  username: string;
  email: string;
  profile_image?: string | null;
  created_at: string;
  onboarding_completed: boolean;
  preferred_genres: string[];
}

export interface RecommendationConfig {
  weight_cf: number;
  weight_content: number;
  weight_popularity: number;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export function tmdbImg(path?: string | null, size: "w500" | "w780" | "original" = "w500"): string {
  if (!path) return "";
  if (path.startsWith("http")) return path;
  return `https://image.tmdb.org/t/p/${size}${path}`;
}

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("viewmore_token");
}

export function setToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) localStorage.setItem("viewmore_token", token);
  else localStorage.removeItem("viewmore_token");
}

async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers = new Headers(init.headers);
  if (!headers.has("Content-Type") && init.body) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers,
    cache: "no-store",
  });

  if (!res.ok) {
    const errBody = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errBody.detail || "API request failed");
  }
  return res.json() as Promise<T>;
}

export const api = {
  // Auth
  register: (payload: { username: string; email: string; password: string }) =>
    apiFetch<{ access_token: string; user: UserProfile }>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  login: (payload: { email: string; password: string }) =>
    apiFetch<{ access_token: string; user: UserProfile }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  neonSync: (payload: { neon_auth_id: string; email: string; name?: string; profile_image?: string }) =>
    apiFetch<{ access_token: string; user: UserProfile }>("/api/auth/neon-sync", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getMe: () => apiFetch<UserProfile>("/api/auth/me"),

  // Movies & TV
  getTrending: (mediaType: "all" | "movie" | "tv" = "all", limit = 16) =>
    apiFetch<MovieSummary[]>(`/api/movies/trending?media_type=${mediaType}&limit=${limit}`),
  getPopular: (mediaType: "movie" | "tv" = "movie", limit = 16) =>
    apiFetch<MovieSummary[]>(`/api/movies/popular?media_type=${mediaType}&limit=${limit}`),
  getTopRated: (mediaType: "movie" | "tv" = "movie", limit = 16) =>
    apiFetch<MovieSummary[]>(`/api/movies/top-rated?media_type=${mediaType}&limit=${limit}`),
  getByGenre: (genre: string, limit = 16) =>
    apiFetch<MovieSummary[]>(`/api/movies/genre/${encodeURIComponent(genre)}?limit=${limit}`),
  searchMovies: (q: string, limit = 24) =>
    apiFetch<MovieSummary[]>(`/api/movies/search?q=${encodeURIComponent(q)}&limit=${limit}`),
  getMovieDetail: (id: number) => apiFetch<MovieDetail>(`/api/movies/${id}`),
  getSimilarMovies: (id: number, limit = 12) =>
    apiFetch<RecommendedMovie[]>(`/api/movies/${id}/similar?limit=${limit}`),

  // Recommendations
  getForYou: (limit = 16) => apiFetch<RecommendedMovie[]>(`/api/recommendations/for-you?limit=${limit}`),
  getBecauseYouWatched: (limit = 12) =>
    apiFetch<RecommendedMovie[]>(`/api/recommendations/because-you-watched?limit=${limit}`),
  getRecConfig: () => apiFetch<RecommendationConfig>("/api/recommendations/config"),
  updateRecConfig: (cfg: RecommendationConfig) =>
    apiFetch<RecommendationConfig>("/api/recommendations/config", {
      method: "PUT",
      body: JSON.stringify(cfg),
    }),

  // User Actions
  getWatchlist: () => apiFetch<MovieSummary[]>("/api/user/watchlist"),
  toggleWatchlist: (movieId: number) =>
    apiFetch<{ in_watchlist: boolean; movie_id: number }>("/api/user/watchlist", {
      method: "POST",
      body: JSON.stringify({ movie_id: movieId }),
    }),
  getContinueWatching: () => apiFetch<WatchHistoryItem[]>("/api/user/continue-watching"),
  recordWatchHistory: (movieId: number, progress: number, duration = 5400) =>
    apiFetch("/api/user/watch-history", {
      method: "POST",
      body: JSON.stringify({ movie_id: movieId, progress, duration }),
    }),
  rateMovie: (movieId: number, rating: number) =>
    apiFetch("/api/user/ratings", {
      method: "POST",
      body: JSON.stringify({ movie_id: movieId, rating }),
    }),
  logInteraction: (movieId: number, eventType: "view" | "play" | "like" | "dislike") =>
    apiFetch("/api/user/interactions", {
      method: "POST",
      body: JSON.stringify({ movie_id: movieId, event_type: eventType }),
    }),
  updatePreferences: (payload: {
    preferred_genres: string[];
    preferred_movie_ids: number[];
    onboarding_completed: boolean;
  }) =>
    apiFetch("/api/user/preferences", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
};
