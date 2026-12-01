# Viewmore – Personalized Movie & TV Show Recommendation Platform

Production-style streaming discovery platform powered by **Next.js (App Router)**, **FastAPI**, **Neon Serverless PostgreSQL**, **Neon Managed Better Auth**, **TMDB API**, and a **Hybrid ML Recommendation Engine** (TF-IDF Content-Based Filtering, User/Item Collaborative Filtering, TruncatedSVD Matrix Factorization, and Cold-Start handling).

## Project Structure

- `frontend/` — Next.js 15 App Router, TypeScript, Tailwind CSS, Framer Motion, Lucide React, `@neondatabase/auth`
- `backend/` — FastAPI, SQLAlchemy ORM, Alembic migrations, TMDB service, Hybrid Recommender, MovieLens 1M pipeline
- `neon.ts` — Neon project configuration (`postgres` + `auth`)

## Quick Start

### 1. Link Neon & Deploy Managed Better Auth
```powershell
neon login
neon link --project-id orange-breeze-01233091 --branch production
neon deploy
```
Copy the generated `DATABASE_URL`, `NEON_AUTH_BASE_URL`, `NEON_AUTH_COOKIE_SECRET`, and `NEXT_PUBLIC_NEON_AUTH_BASE_URL` into `frontend/.env.local` and `backend/.env` (along with your `TMDB_API_KEY`).

### 2. Run Database Migrations & Optional MovieLens 1M Training
```powershell
cd backend
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\python.exe -m app.ml.movielens_pipeline
```

### 3. Start Backend & Frontend
```powershell
# Terminal 1 (Backend)
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000

# Terminal 2 (Frontend)
cd frontend
npm run dev
```
