import time
from typing import Any, Dict, List, Optional, Tuple

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.models import Movie

settings = get_settings()

TMDB_MOVIE_GENRES: Dict[int, str] = {
    28: "Action",
    12: "Adventure",
    16: "Animation",
    35: "Comedy",
    80: "Crime",
    99: "Documentary",
    18: "Drama",
    10751: "Family",
    14: "Fantasy",
    36: "History",
    27: "Horror",
    10402: "Music",
    9648: "Mystery",
    10749: "Romance",
    878: "Science Fiction",
    10770: "TV Movie",
    53: "Thriller",
    10752: "War",
    37: "Western",
    10759: "Action & Adventure",
    10765: "Sci-Fi & Fantasy",
}

# Fallback catalog used ONLY when TMDB_API_KEY is missing or TMDB is unreachable
FALLBACK_CATALOG: List[Dict[str, Any]] = [
    {
        "tmdb_id": 157336,
        "movielens_id": 109487,
        "title": "Interstellar",
        "overview": "The adventures of a group of explorers who make use of a newly discovered wormhole to surpass the limitations on human space travel and conquer the vast distances involved in an interstellar voyage.",
        "poster_path": "/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg",
        "backdrop_path": "/rAiYTfKGqDCRIIqo664sY9XZIvQ.jpg",
        "release_date": "2014-11-05",
        "media_type": "movie",
        "genres": ["Adventure", "Drama", "Science Fiction"],
        "keywords": ["space travel", "wormhole", "black hole", "relativity", "astronaut", "survival"],
        "cast_names": ["Matthew McConaughey", "Anne Hathaway", "Jessica Chastain", "Michael Caine"],
        "director": "Christopher Nolan",
        "runtime": 169,
        "popularity": 185.4,
        "vote_average": 8.4,
    },
    {
        "tmdb_id": 286217,
        "movielens_id": 134130,
        "title": "The Martian",
        "overview": "During a manned mission to Mars, Astronaut Mark Watney is presumed dead after a fierce storm and left behind by his crew. But Watney has survived and finds himself stranded and alone on the hostile planet.",
        "poster_path": "/5BHuvQ6p9kfc091Z8RiFNhCwL4b.jpg",
        "backdrop_path": "/sy3e2e4JwdAtd2oZGA2uUilZe8j.jpg",
        "release_date": "2015-09-30",
        "media_type": "movie",
        "genres": ["Drama", "Adventure", "Science Fiction"],
        "keywords": ["mars", "astronaut", "survival", "space travel", "nasa", "rescue"],
        "cast_names": ["Matt Damon", "Jessica Chastain", "Kristen Wiig", "Jeff Daniels"],
        "director": "Ridley Scott",
        "runtime": 144,
        "popularity": 112.6,
        "vote_average": 7.7,
    },
    {
        "tmdb_id": 49047,
        "movielens_id": 104841,
        "title": "Gravity",
        "overview": "Dr. Ryan Stone, a brilliant medical engineer on her first Shuttle mission, with veteran astronaut Matt Kowalski in command of his last flight before retiring.",
        "poster_path": "/kZ2nHzkh4nK3E1P1yK4l8kQ2hZ9.jpg",
        "backdrop_path": "/a2oP0k2l0v4x4k2Q2hZ9kZ2nHzk.jpg",
        "release_date": "2013-10-03",
        "media_type": "movie",
        "genres": ["Science Fiction", "Thriller", "Drama"],
        "keywords": ["space", "astronaut", "survival", "orbit", "space station"],
        "cast_names": ["Sandra Bullock", "George Clooney", "Ed Harris"],
        "director": "Alfonso Cuarón",
        "runtime": 91,
        "popularity": 98.2,
        "vote_average": 7.2,
    },
    {
        "tmdb_id": 329865,
        "movielens_id": 164179,
        "title": "Arrival",
        "overview": "Taking place after alien crafts land around the world, an expert linguist is recruited by the military to determine whether they come in peace or are a threat.",
        "poster_path": "/x2FJsf1ElAgr63Y3PNPtJrcmpoe.jpg",
        "backdrop_path": "/yIZ1xendyqKvY3FGeeUYUd5X9Mm.jpg",
        "release_date": "2016-11-10",
        "media_type": "movie",
        "genres": ["Drama", "Science Fiction", "Mystery"],
        "keywords": ["alien", "linguistics", "time", "communication", "first contact"],
        "cast_names": ["Amy Adams", "Jeremy Renner", "Forest Whitaker"],
        "director": "Denis Villeneuve",
        "runtime": 116,
        "popularity": 124.8,
        "vote_average": 7.6,
    },
    {
        "tmdb_id": 27205,
        "movielens_id": 79132,
        "title": "Inception",
        "overview": "Cobb, a skilled thief who commits corporate espionage by infiltrating the subconscious of his targets is offered a chance to regain his old life as payment for a task considered to be impossible.",
        "poster_path": "/oYuLEt3zVCKq57qu2F8dT7NIa6f.jpg",
        "backdrop_path": "/8ZTVqvKDQ8emSGUEMjsS4yHAwrp.jpg",
        "release_date": "2010-07-15",
        "media_type": "movie",
        "genres": ["Action", "Science Fiction", "Adventure"],
        "keywords": ["dream", "subconscious", "heist", "mind bending", "memory"],
        "cast_names": ["Leonardo DiCaprio", "Joseph Gordon-Levitt", "Elliot Page", "Tom Hardy"],
        "director": "Christopher Nolan",
        "runtime": 148,
        "popularity": 176.3,
        "vote_average": 8.4,
    },
    {
        "tmdb_id": 155,
        "movielens_id": 58559,
        "title": "The Dark Knight",
        "overview": "Batman raises the stakes in his war on crime. With the help of Lt. Jim Gordon and District Attorney Harvey Dent, Batman sets out to dismantle the remaining criminal organizations.",
        "poster_path": "/qJ2tW6WMUDux911r6m7haRef0WH.jpg",
        "backdrop_path": "/nMKdUUepR0i5zn0y1T4CsSB5chy.jpg",
        "release_date": "2008-07-16",
        "media_type": "movie",
        "genres": ["Drama", "Action", "Crime", "Thriller"],
        "keywords": ["superhero", "gotham", "joker", "vigilante", "crime fighter"],
        "cast_names": ["Christian Bale", "Heath Ledger", "Aaron Eckhart", "Michael Caine"],
        "director": "Christopher Nolan",
        "runtime": 152,
        "popularity": 168.0,
        "vote_average": 8.5,
    },
    {
        "tmdb_id": 438631,
        "movielens_id": None,
        "title": "Dune",
        "overview": "Paul Atreides, a brilliant and gifted young man born into a great destiny beyond his understanding, must travel to the most dangerous planet in the universe to ensure the future of his family and his people.",
        "poster_path": "/d5NXSklXo0qyIYkgV94XAgMIckC.jpg",
        "backdrop_path": "/jYEW5xZkZk2WTrdbMGAPFuBqbDc.jpg",
        "release_date": "2021-09-15",
        "media_type": "movie",
        "genres": ["Science Fiction", "Adventure"],
        "keywords": ["desert planet", "prophecy", "empire", "spice", "space opera"],
        "cast_names": ["Timothée Chalamet", "Rebecca Ferguson", "Oscar Isaac", "Zendaya"],
        "director": "Denis Villeneuve",
        "runtime": 155,
        "popularity": 154.2,
        "vote_average": 7.8,
    },
    {
        "tmdb_id": 335984,
        "movielens_id": 176371,
        "title": "Blade Runner 2049",
        "overview": "Thirty years after the events of the first film, a new blade runner, LAPD Officer K, unearths a long-buried secret that has the potential to plunge what's left of society into chaos.",
        "poster_path": "/gajva2L0rPYkEWjzgFlBXCAVBE5.jpg",
        "backdrop_path": "/ilRyazdMJwN05exqhwK4tMKBYZs.jpg",
        "release_date": "2017-10-04",
        "media_type": "movie",
        "genres": ["Science Fiction", "Drama"],
        "keywords": ["cyberpunk", "android", "dystopia", "noir", "artificial intelligence"],
        "cast_names": ["Ryan Gosling", "Harrison Ford", "Ana de Armas", "Jared Leto"],
        "director": "Denis Villeneuve",
        "runtime": 164,
        "popularity": 119.5,
        "vote_average": 7.6,
    },
    {
        "tmdb_id": 603,
        "movielens_id": 2571,
        "title": "The Matrix",
        "overview": "Set in the 22nd century, The Matrix tells the story of a computer hacker who joins a group of underground insurgents fighting the vast and powerful computers who now rule the earth.",
        "poster_path": "/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg",
        "backdrop_path": "/ncEsesgOJDNrTUED89hYbA117wo.jpg",
        "release_date": "1999-03-31",
        "media_type": "movie",
        "genres": ["Action", "Science Fiction"],
        "keywords": ["virtual reality", "hacker", "simulation", "cyberpunk", "martial arts"],
        "cast_names": ["Keanu Reeves", "Laurence Fishburne", "Carrie-Anne Moss"],
        "director": "Lana Wachowski",
        "runtime": 136,
        "popularity": 141.7,
        "vote_average": 8.2,
    },
    {
        "tmdb_id": 496243,
        "movielens_id": 202439,
        "title": "Parasite",
        "overview": "All unemployed, Ki-taek's family takes peculiar interest in the wealthy and glamorous Parks for their livelihood until they get entangled in an unexpected incident.",
        "poster_path": "/7IiTTgloJzvGI1TAYymCfbfl3vT.jpg",
        "backdrop_path": "/TU9NIjwzjoKPwQHoHshkFcQUCG.jpg",
        "release_date": "2019-05-30",
        "media_type": "movie",
        "genres": ["Comedy", "Thriller", "Drama"],
        "keywords": ["class divide", "satire", "con artist", "family", "twist"],
        "cast_names": ["Song Kang-ho", "Lee Sun-kyun", "Cho Yeo-jeong"],
        "director": "Bong Joon-ho",
        "runtime": 133,
        "popularity": 135.4,
        "vote_average": 8.5,
    },
    {
        "tmdb_id": 66732,
        "movielens_id": None,
        "title": "Stranger Things",
        "overview": "When a young boy vanishes, a small town uncovers a mystery involving secret experiments, terrifying supernatural forces, and one strange little girl.",
        "poster_path": "/49WJfeN0moxb9IPfGn8AIqMGskD.jpg",
        "backdrop_path": "/56v2KjBlU4XaOv9rVYEQypROD7P.jpg",
        "release_date": "2016-07-15",
        "media_type": "tv",
        "genres": ["Drama", "Sci-Fi & Fantasy", "Mystery"],
        "keywords": ["1980s", "supernatural", "parallel dimension", "small town"],
        "cast_names": ["Millie Bobby Brown", "Finn Wolfhard", "Winona Ryder", "David Harbour"],
        "director": "The Duffer Brothers",
        "runtime": 50,
        "popularity": 210.5,
        "vote_average": 8.6,
    },
    {
        "tmdb_id": 95396,
        "movielens_id": None,
        "title": "Severance",
        "overview": "Mark leads a team of office workers whose memories have been surgically divided between their work and personal lives. When a mysterious colleague appears outside of work, it begins a journey to discover the truth about their jobs.",
        "poster_path": "/lFf6LLrQjYldcZItzOkGmMMigP7.jpg",
        "backdrop_path": "/t2rAdgjSh0WYbXzdOB5zTDqzdCI.jpg",
        "release_date": "2022-02-17",
        "media_type": "tv",
        "genres": ["Drama", "Mystery", "Sci-Fi & Fantasy"],
        "keywords": ["corporate", "memory", "psychological thriller", "dystopia"],
        "cast_names": ["Adam Scott", "Britt Lower", "Zach Cherry", "John Turturro"],
        "director": "Ben Stiller",
        "runtime": 50,
        "popularity": 165.8,
        "vote_average": 8.4,
    },
    {
        "tmdb_id": 1396,
        "movielens_id": None,
        "title": "Breaking Bad",
        "overview": "Walter White, a New Mexico chemistry teacher, is diagnosed with Stage III cancer and given a prognosis of only two years left to live. He becomes filled with a sense of fearlessness and an unrelenting desire to secure his family's financial future.",
        "poster_path": "/ztkUQFLlC19CCMYHW9o1zWhJRNq.jpg",
        "backdrop_path": "/tsRy63Mu5cu8etL1X7ZLyf7UP1M.jpg",
        "release_date": "2008-01-20",
        "media_type": "tv",
        "genres": ["Drama", "Crime"],
        "keywords": ["cartel", "chemistry", "antihero", "crime empire"],
        "cast_names": ["Bryan Cranston", "Aaron Paul", "Anna Gunn"],
        "director": "Vince Gilligan",
        "runtime": 47,
        "popularity": 195.0,
        "vote_average": 8.9,
    },
    {
        "tmdb_id": 361743,
        "movielens_id": None,
        "title": "Top Gun: Maverick",
        "overview": "After more than thirty years of service as one of the Navy's top aviators, Pete Maverick Mitchell is where he belongs, pushing the envelope as a courageous test pilot.",
        "poster_path": "/62HCnUTziyWcpDaBO2i1DX17ljH.jpg",
        "backdrop_path": "/AaV1YIdWKnjAIAOe8UUKBFm327v.jpg",
        "release_date": "2022-05-24",
        "media_type": "movie",
        "genres": ["Action", "Drama"],
        "keywords": ["fighter pilot", "aviation", "military", "sequel"],
        "cast_names": ["Tom Cruise", "Miles Teller", "Jennifer Connelly"],
        "director": "Joseph Kosinski",
        "runtime": 131,
        "popularity": 149.3,
        "vote_average": 8.2,
    },
    {
        "tmdb_id": 76341,
        "movielens_id": 122882,
        "title": "Mad Max: Fury Road",
        "overview": "An apocalyptic story set in the furthest reaches of our planet, in a stark desert landscape where humanity is broken, and most everyone is crazed fighting for the necessities of life.",
        "poster_path": "/hA2ple9q4qnwxp3hKVNhroipsir.jpg",
        "backdrop_path": "/gNBCvt4G7cY1N81P2xQ4d6H8P2x.jpg",
        "release_date": "2015-05-13",
        "media_type": "movie",
        "genres": ["Action", "Adventure", "Science Fiction"],
        "keywords": ["post-apocalyptic", "desert", "car chase", "survival"],
        "cast_names": ["Tom Hardy", "Charlize Theron", "Nicholas Hoult"],
        "director": "George Miller",
        "runtime": 120,
        "popularity": 131.0,
        "vote_average": 7.6,
    },
]


class TMDBService:
    def __init__(self) -> None:
        self._cache: Dict[str, Tuple[float, Any]] = {}
        self._ttl_seconds = 900  # 15 minutes
        self._http_client: Optional[httpx.AsyncClient] = None

    def _get_client(self) -> httpx.AsyncClient:
        if self._http_client is None or self._http_client.is_closed:
            self._http_client = httpx.AsyncClient(
                timeout=8.0,
                limits=httpx.Limits(max_keepalive_connections=20, max_connections=50),
            )
        return self._http_client

    def _has_credentials(self) -> bool:
        return bool(settings.TMDB_API_KEY or settings.TMDB_READ_ACCESS_TOKEN)

    def _get_cached(self, key: str) -> Optional[Any]:
        entry = self._cache.get(key)
        if not entry:
            return None
        ts, data = entry
        if time.time() - ts > self._ttl_seconds:
            self._cache.pop(key, None)
            return None
        return data

    def _set_cached(self, key: str, data: Any) -> None:
        self._cache[key] = (time.time(), data)

    async def _request(self, path: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        if not self._has_credentials():
            return None

        query_params = dict(params or {})
        headers = {"Accept": "application/json"}
        if settings.TMDB_READ_ACCESS_TOKEN:
            headers["Authorization"] = f"Bearer {settings.TMDB_READ_ACCESS_TOKEN}"
        elif settings.TMDB_API_KEY:
            query_params["api_key"] = settings.TMDB_API_KEY

        cache_key = f"raw:{path}:{sorted(query_params.items())}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        url = f"{settings.TMDB_BASE_URL}{path}"
        try:
            client = self._get_client()
            resp = await client.get(url, params=query_params, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            self._set_cached(cache_key, data)
            return data
        except Exception:
            # Never propagate raw httpx exceptions that may contain query params (api_key)
            return None

    def ensure_fallback_seeded(self, db: Session) -> None:
        existing_count = db.query(Movie).count()
        if existing_count > 0:
            return
        for item in FALLBACK_CATALOG:
            movie = Movie(**item)
            db.add(movie)
        db.commit()

    def _normalize_tmdb_item(self, raw: Dict[str, Any], media_type_override: Optional[str] = None) -> Dict[str, Any]:
        media_type = media_type_override or raw.get("media_type") or ("tv" if "first_air_date" in raw else "movie")
        title = raw.get("title") or raw.get("name") or "Untitled"
        release_date = raw.get("release_date") or raw.get("first_air_date") or ""

        genres: List[str] = []
        if isinstance(raw.get("genres"), list):
            genres = [g["name"] for g in raw["genres"] if isinstance(g, dict) and g.get("name")]
        elif isinstance(raw.get("genre_ids"), list):
            genres = [TMDB_MOVIE_GENRES[gid] for gid in raw["genre_ids"] if gid in TMDB_MOVIE_GENRES]

        return {
            "tmdb_id": raw["id"],
            "title": title,
            "overview": raw.get("overview") or "",
            "poster_path": raw.get("poster_path"),
            "backdrop_path": raw.get("backdrop_path"),
            "release_date": release_date,
            "media_type": media_type,
            "genres": genres,
            "popularity": float(raw.get("popularity") or 0.0),
            "vote_average": float(raw.get("vote_average") or 0.0),
        }

    def upsert_movie(self, db: Session, data: Dict[str, Any]) -> Movie:
        movie = db.query(Movie).filter(Movie.tmdb_id == data["tmdb_id"]).first()
        if movie:
            for field in ["title", "overview", "poster_path", "backdrop_path", "release_date", "media_type", "popularity", "vote_average"]:
                if data.get(field) is not None:
                    setattr(movie, field, data[field])
            if data.get("genres"):
                movie.genres = data["genres"]
            for extra in ["keywords", "cast_names", "director", "runtime"]:
                if data.get(extra):
                    setattr(movie, extra, data[extra])
        else:
            movie = Movie(
                tmdb_id=data["tmdb_id"],
                title=data["title"],
                overview=data.get("overview"),
                poster_path=data.get("poster_path"),
                backdrop_path=data.get("backdrop_path"),
                release_date=data.get("release_date"),
                media_type=data.get("media_type", "movie"),
                genres=data.get("genres", []),
                keywords=data.get("keywords", []),
                cast_names=data.get("cast_names", []),
                director=data.get("director"),
                runtime=data.get("runtime"),
                popularity=float(data.get("popularity", 0.0)),
                vote_average=float(data.get("vote_average", 0.0)),
            )
            db.add(movie)
        db.commit()
        db.refresh(movie)
        return movie

    def upsert_movies_batch(self, db: Session, items: List[Dict[str, Any]]) -> List[Movie]:
        if not items:
            return []
        tmdb_ids = [d["tmdb_id"] for d in items]
        existing_rows = db.query(Movie).filter(Movie.tmdb_id.in_(tmdb_ids)).all()
        by_tmdb_id = {m.tmdb_id: m for m in existing_rows}

        ordered_movies: List[Movie] = []
        for data in items:
            tid = data["tmdb_id"]
            movie = by_tmdb_id.get(tid)
            if movie:
                for field in ["title", "overview", "poster_path", "backdrop_path", "release_date", "media_type", "popularity", "vote_average"]:
                    if data.get(field) is not None:
                        setattr(movie, field, data[field])
                if data.get("genres"):
                    movie.genres = data["genres"]
                for extra in ["keywords", "cast_names", "director", "runtime"]:
                    if data.get(extra):
                        setattr(movie, extra, data[extra])
            else:
                movie = Movie(
                    tmdb_id=tid,
                    title=data["title"],
                    overview=data.get("overview"),
                    poster_path=data.get("poster_path"),
                    backdrop_path=data.get("backdrop_path"),
                    release_date=data.get("release_date"),
                    media_type=data.get("media_type", "movie"),
                    genres=data.get("genres", []),
                    keywords=data.get("keywords", []),
                    cast_names=data.get("cast_names", []),
                    director=data.get("director"),
                    runtime=data.get("runtime"),
                    popularity=float(data.get("popularity", 0.0)),
                    vote_average=float(data.get("vote_average", 0.0)),
                )
                db.add(movie)
                by_tmdb_id[tid] = movie
            ordered_movies.append(movie)

        db.commit()
        for m in ordered_movies:
            db.refresh(m)
            db.expunge(m)
        return ordered_movies

    async def get_trending(self, db: Session, media_type: str = "all", limit: int = 20) -> List[Movie]:
        list_key = f"list:trending:{media_type}:{limit}"
        cached = self._get_cached(list_key)
        if cached is not None:
            return cached

        data = await self._request(f"/trending/{media_type}/week")
        if data and data.get("results"):
            items = [
                self._normalize_tmdb_item(raw)
                for raw in data["results"][:limit]
                if raw.get("media_type") != "person"
            ]
            movies = self.upsert_movies_batch(db, items)
            self._set_cached(list_key, movies)
            return movies

        self.ensure_fallback_seeded(db)
        q = db.query(Movie)
        if media_type in ("movie", "tv"):
            q = q.filter(Movie.media_type == media_type)
        return q.order_by(Movie.popularity.desc()).limit(limit).all()

    async def get_popular(self, db: Session, media_type: str = "movie", limit: int = 20) -> List[Movie]:
        list_key = f"list:popular:{media_type}:{limit}"
        cached = self._get_cached(list_key)
        if cached is not None:
            return cached

        endpoint = "/tv/popular" if media_type == "tv" else "/movie/popular"
        data = await self._request(endpoint)
        if data and data.get("results"):
            items = [self._normalize_tmdb_item(raw, media_type) for raw in data["results"][:limit]]
            movies = self.upsert_movies_batch(db, items)
            self._set_cached(list_key, movies)
            return movies

        self.ensure_fallback_seeded(db)
        return (
            db.query(Movie)
            .filter(Movie.media_type == media_type)
            .order_by(Movie.popularity.desc())
            .limit(limit)
            .all()
        )

    async def get_top_rated(self, db: Session, media_type: str = "movie", limit: int = 20) -> List[Movie]:
        list_key = f"list:top_rated:{media_type}:{limit}"
        cached = self._get_cached(list_key)
        if cached is not None:
            return cached

        endpoint = "/tv/top_rated" if media_type == "tv" else "/movie/top_rated"
        data = await self._request(endpoint)
        if data and data.get("results"):
            items = [self._normalize_tmdb_item(raw, media_type) for raw in data["results"][:limit]]
            movies = self.upsert_movies_batch(db, items)
            self._set_cached(list_key, movies)
            return movies

        self.ensure_fallback_seeded(db)
        return (
            db.query(Movie)
            .filter(Movie.media_type == media_type)
            .order_by(Movie.vote_average.desc())
            .limit(limit)
            .all()
        )

    async def get_by_genre(self, db: Session, genre_name: str, limit: int = 20) -> List[Movie]:
        list_key = f"list:genre:{genre_name.lower()}:{limit}"
        cached = self._get_cached(list_key)
        if cached is not None:
            return cached

        genre_id = next(
            (gid for gid, name in TMDB_MOVIE_GENRES.items() if name.lower() == genre_name.lower()),
            None,
        )
        if genre_id:
            data = await self._request("/discover/movie", {"with_genres": genre_id, "sort_by": "popularity.desc"})
            if data and data.get("results"):
                items = [self._normalize_tmdb_item(raw, "movie") for raw in data["results"][:limit]]
                movies = self.upsert_movies_batch(db, items)
                self._set_cached(list_key, movies)
                return movies

        self.ensure_fallback_seeded(db)
        all_movies = db.query(Movie).order_by(Movie.popularity.desc()).all()
        matched = [
            m for m in all_movies
            if any(genre_name.lower() in g.lower() for g in (m.genres or []))
        ]
        return matched[:limit]

    async def search(self, db: Session, query: str, limit: int = 20) -> List[Movie]:
        data = await self._request("/search/multi", {"query": query})
        if data and data.get("results"):
            items = []
            for raw in data["results"]:
                if raw.get("media_type") not in ("movie", "tv"):
                    continue
                items.append(self._normalize_tmdb_item(raw))
                if len(items) >= limit:
                    break
            return self.upsert_movies_batch(db, items)

        self.ensure_fallback_seeded(db)
        return (
            db.query(Movie)
            .filter(Movie.title.ilike(f"%{query}%"))
            .order_by(Movie.popularity.desc())
            .limit(limit)
            .all()
        )

    async def get_movie_details(self, db: Session, movie_id_or_tmdb_id: int) -> Optional[Movie]:
        movie = (
            db.query(Movie)
            .filter((Movie.id == movie_id_or_tmdb_id) | (Movie.tmdb_id == movie_id_or_tmdb_id))
            .first()
        )
        tmdb_id = movie.tmdb_id if movie else movie_id_or_tmdb_id
        media_type = movie.media_type if movie else "movie"

        data = await self._request(f"/{media_type}/{tmdb_id}", {"append_to_response": "credits,keywords"})
        if data:
            norm = self._normalize_tmdb_item(data, media_type)
            credits = data.get("credits") or {}
            cast = [c["name"] for c in (credits.get("cast") or [])[:8] if c.get("name")]
            crew = credits.get("crew") or []
            director = next((c["name"] for c in crew if c.get("job") == "Director"), None)
            kw_obj = data.get("keywords") or {}
            kw_list = kw_obj.get("keywords") or kw_obj.get("results") or []
            keywords = [k["name"] for k in kw_list[:12] if k.get("name")]
            norm["cast_names"] = cast
            norm["director"] = director
            norm["keywords"] = keywords
            norm["runtime"] = data.get("runtime") or (data.get("episode_run_time") or [None])[0]
            return self.upsert_movie(db, norm)

        self.ensure_fallback_seeded(db)
        return (
            db.query(Movie)
            .filter((Movie.id == movie_id_or_tmdb_id) | (Movie.tmdb_id == movie_id_or_tmdb_id))
            .first()
        )


tmdb_service = TMDBService()
