"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import MediaCard from "@/components/MediaCard";
import { api, getToken, MovieSummary } from "@/lib/api";

const GENRES = ["All", "Action", "Adventure", "Comedy", "Drama", "Science Fiction", "Thriller"];

export default function MoviesPage() {
  const router = useRouter();
  const [genre, setGenre] = useState("All");
  const [movies, setMovies] = useState<MovieSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const req =
      genre === "All" ? api.getPopular("movie", 24) : api.getByGenre(genre, 24);
    req
      .then(setMovies)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [genre]);

  const handleWatchlist = async (movieId: number) => {
    if (!getToken()) {
      router.push("/auth/login");
      return;
    }
    await api.toggleWatchlist(movieId);
  };

  return (
    <div className="min-h-screen pt-24 pb-16 px-4 sm:px-8 max-w-7xl mx-auto space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-black text-white">Movies</h1>
          <p className="text-sm text-zinc-400">Explore popular and genre-curated films</p>
        </div>

        <div className="flex flex-wrap gap-2">
          {GENRES.map((g) => (
            <button
              key={g}
              onClick={() => setGenre(g)}
              className={`px-3.5 py-1.5 rounded-full text-xs font-semibold transition ${
                genre === g
                  ? "bg-red-600 text-white"
                  : "bg-white/5 text-zinc-300 hover:bg-white/15"
              }`}
            >
              {g}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-5">
          {Array.from({ length: 10 }).map((_, i) => (
            <div key={i} className="h-80 rounded-2xl bg-zinc-900 animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-5">
          {movies.map((m) => (
            <MediaCard key={m.id} movie={m} onAddWatchlist={handleWatchlist} />
          ))}
        </div>
      )}
    </div>
  );
}
