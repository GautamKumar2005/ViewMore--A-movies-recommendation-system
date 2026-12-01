import asyncio
import os
import tempfile
from pathlib import Path

import httpx
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app
from app.models.models import Movie
from app.services.recommender import recommender_service
from app.services.tmdb import tmdb_service


def setup_test_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    return engine, TestingSessionLocal, Path(path)


def test_content_based_interstellar_similarity():
    engine, TestingSessionLocal, db_path = setup_test_db()
    db = TestingSessionLocal()
    try:
        tmdb_service.ensure_fallback_seeded(db)
        interstellar = db.query(Movie).filter_by(title="Interstellar").first()
        assert interstellar is not None

        similar = recommender_service.recommend_similar_to_movie(db, interstellar.id, top_k=5)
        titles = [m.title for m, _, _ in similar]
        assert any(t in titles for t in ["The Martian", "Gravity", "Arrival", "Inception"])
        assert all(reason for _, _, reason in similar)
    finally:
        db.close()
        engine.dispose()
        if db_path.exists():
            db_path.unlink()


def test_auth_onboarding_and_hybrid_recommendations():
    engine, TestingSessionLocal, db_path = setup_test_db()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    async def run_flow():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            # 1. Register user
            reg = await client.post(
                "/api/auth/register",
                json={
                    "username": "testviewer",
                    "email": "viewer@example.com",
                    "password": "password123",
                },
            )
            assert reg.status_code == 201
            token = reg.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            # 2. Fetch trending (seeds catalog)
            trending = await client.get("/api/movies/trending")
            assert trending.status_code == 200
            movies = trending.json()
            assert len(movies) > 0

            # 3. Cold-start recommendations before onboarding
            recs_cold = await client.get("/api/recommendations/for-you", headers=headers)
            assert recs_cold.status_code == 200
            assert len(recs_cold.json()) > 0
            assert recs_cold.json()[0]["strategy"] == "cold_start"

            # 4. Complete onboarding preferences
            prefs = await client.put(
                "/api/user/preferences",
                headers=headers,
                json={
                    "preferred_genres": ["Science Fiction", "Drama"],
                    "preferred_movie_ids": [movies[0]["id"]],
                    "onboarding_completed": True,
                },
            )
            assert prefs.status_code == 200
            assert prefs.json()["onboarding_completed"] is True

            # 5. Log interactions -> transitions to hybrid
            for m in movies[:4]:
                await client.post(
                    "/api/user/ratings", headers=headers, json={"movie_id": m["id"], "rating": 4.5}
                )
                await client.post(
                    "/api/user/watch-history",
                    headers=headers,
                    json={"movie_id": m["id"], "progress": 85.0, "duration": 5400},
                )

            recs_hybrid = await client.get("/api/recommendations/for-you", headers=headers)
            assert recs_hybrid.status_code == 200
            data = recs_hybrid.json()
            assert len(data) > 0
            assert data[0]["strategy"] == "hybrid"
            assert len(data[0]["explanation"]) > 0

    try:
        asyncio.run(run_flow())
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
        if db_path.exists():
            db_path.unlink()
