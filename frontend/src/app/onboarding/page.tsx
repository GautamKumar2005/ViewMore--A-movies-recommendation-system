"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Check, Sparkles } from "lucide-react";
import { api, getToken, MovieSummary, tmdbImg } from "@/lib/api";

const GENRES = [
  "Action",
  "Adventure",
  "Animation",
  "Comedy",
  "Crime",
  "Drama",
  "Fantasy",
  "Horror",
  "Mystery",
  "Romance",
  "Science Fiction",
  "Thriller",
];

export default function OnboardingPage() {
  const router = useRouter();
  const [selectedGenres, setSelectedGenres] = useState<string[]>([]);
  const [selectedMovies, setSelectedMovies] = useState<number[]>([]);
  const [movies, setMovies] = useState<MovieSummary[]>([]);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!getToken()) {
      router.push("/auth/login");
      return;
    }
    api.getPopular("movie", 12).then(setMovies).catch(console.error);
  }, [router]);

  const toggleGenre = (g: string) => {
    setSelectedGenres((prev) =>
      prev.includes(g) ? prev.filter((x) => x !== g) : [...prev, g]
    );
  };

  const toggleMovie = (id: number) => {
    setSelectedMovies((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const handleFinish = async () => {
    setSaving(true);
    try {
      await api.updatePreferences({
        preferred_genres: selectedGenres,
        preferred_movie_ids: selectedMovies,
        onboarding_completed: true,
      });
      router.push("/");
    } catch (err) {
      console.error(err);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="min-h-screen pt-24 pb-16 px-4 sm:px-8 max-w-5xl mx-auto space-y-10">
      <div className="space-y-2">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-600/20 border border-purple-500/30 text-purple-300 text-xs font-semibold">
          <Sparkles className="w-3.5 h-3.5" />
          Personalize Your Feed
        </div>
        <h1 className="text-3xl sm:text-4xl font-black text-white">
          Tell us what you love to watch
        </h1>
        <p className="text-sm text-zinc-400">
          Pick your favourite genres and a few titles to jump-start Viewmore&apos;s hybrid recommendation engine.
        </p>
      </div>

      <div className="space-y-4">
        <h2 className="text-lg font-bold text-white">1. Favourite Genres</h2>
        <div className="flex flex-wrap gap-2.5">
          {GENRES.map((genre) => {
            const active = selectedGenres.includes(genre);
            return (
              <button
                key={genre}
                onClick={() => toggleGenre(genre)}
                className={`px-4 py-2 rounded-full text-sm font-medium border transition ${
                  active
                    ? "bg-red-600 border-red-500 text-white shadow-md shadow-red-600/25"
                    : "bg-white/5 border-white/10 text-zinc-300 hover:bg-white/10"
                }`}
              >
                {genre}
              </button>
            );
          })}
        </div>
      </div>

      <div className="space-y-4">
        <h2 className="text-lg font-bold text-white">2. Movies You Like</h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
          {movies.map((m) => {
            const active = selectedMovies.includes(m.id);
            const poster = tmdbImg(m.poster_path, "w500");
            return (
              <button
                key={m.id}
                onClick={() => toggleMovie(m.id)}
                className={`relative rounded-xl overflow-hidden border text-left transition group ${
                  active ? "border-purple-500 ring-2 ring-purple-500/50" : "border-white/10"
                }`}
              >
                <div className="aspect-[2/3] bg-zinc-900">
                  {poster ? (
                    <img src={poster} alt={m.title} className="w-full h-full object-cover" />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center p-3 text-xs text-zinc-400">
                      {m.title}
                    </div>
                  )}
                </div>
                {active && (
                  <div className="absolute top-2 right-2 w-7 h-7 rounded-full bg-purple-600 text-white flex items-center justify-center shadow">
                    <Check className="w-4 h-4" />
                  </div>
                )}
                <div className="p-2.5 bg-[#12121a]">
                  <p className="text-xs font-semibold text-white truncate">{m.title}</p>
                </div>
              </button>
            );
          })}
        </div>
      </div>

      <div className="flex justify-end">
        <button
          onClick={handleFinish}
          disabled={saving}
          className="px-8 py-3 rounded-xl bg-gradient-to-r from-red-600 to-purple-600 hover:from-red-500 hover:to-purple-500 text-white font-bold text-sm shadow-lg transition disabled:opacity-50"
        >
          {saving ? "Saving preferences..." : "Start Watching"}
        </button>
      </div>
    </div>
  );
}
