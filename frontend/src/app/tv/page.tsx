"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import MediaCard from "@/components/MediaCard";
import { api, getToken, MovieSummary } from "@/lib/api";

export default function TvShowsPage() {
  const router = useRouter();
  const [shows, setShows] = useState<MovieSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .getPopular("tv", 24)
      .then(setShows)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const handleWatchlist = async (movieId: number) => {
    if (!getToken()) {
      router.push("/auth/login");
      return;
    }
    await api.toggleWatchlist(movieId);
  };

  return (
    <div className="min-h-screen pt-24 pb-16 px-4 sm:px-8 max-w-7xl mx-auto space-y-8">
      <div>
        <h1 className="text-3xl font-black text-white">TV Shows</h1>
        <p className="text-sm text-zinc-400">Binge-worthy series from around the world</p>
      </div>

      {loading ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-5">
          {Array.from({ length: 10 }).map((_, i) => (
            <div key={i} className="h-80 rounded-2xl bg-zinc-900 animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-5">
          {shows.map((s) => (
            <MediaCard key={s.id} movie={s} onAddWatchlist={handleWatchlist} />
          ))}
        </div>
      )}
    </div>
  );
}
