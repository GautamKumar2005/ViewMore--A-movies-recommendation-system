"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Bookmark } from "lucide-react";
import MediaCard from "@/components/MediaCard";
import { api, getToken, MovieSummary, WatchHistoryItem } from "@/lib/api";

export default function MyListPage() {
  const [watchlist, setWatchlist] = useState<MovieSummary[]>([]);
  const [history, setHistory] = useState<WatchHistoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [authed, setAuthed] = useState(false);

  const load = async () => {
    if (!getToken()) {
      setAuthed(false);
      setLoading(false);
      return;
    }
    setAuthed(true);
    setLoading(true);
    try {
      const [wl, cw] = await Promise.all([api.getWatchlist(), api.getContinueWatching()]);
      setWatchlist(wl);
      setHistory(cw);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  if (!loading && !authed) {
    return (
      <div className="min-h-screen pt-32 px-4 text-center space-y-4">
        <Bookmark className="w-12 h-12 text-purple-400 mx-auto" />
        <h1 className="text-2xl font-bold text-white">Sign in to view My List</h1>
        <p className="text-sm text-zinc-400">
          Save movies and TV shows to your watchlist and pick up right where you left off.
        </p>
        <Link
          href="/auth/login"
          className="inline-block px-6 py-2.5 rounded-xl bg-red-600 text-white font-semibold text-sm"
        >
          Sign In
        </Link>
      </div>
    );
  }

  return (
    <div className="min-h-screen pt-24 pb-16 px-4 sm:px-8 max-w-7xl mx-auto space-y-12">
      <section className="space-y-4">
        <h1 className="text-3xl font-black text-white">My List</h1>
        {loading ? (
          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-5 gap-5">
            {Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="h-80 rounded-2xl bg-zinc-900 animate-pulse" />
            ))}
          </div>
        ) : watchlist.length === 0 ? (
          <p className="text-sm text-zinc-400">
            Your watchlist is empty. Browse movies and click &quot;+ My List&quot; to save titles.
          </p>
        ) : (
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-5">
            {watchlist.map((m) => (
              <MediaCard
                key={m.id}
                movie={m}
                onAddWatchlist={async (id) => {
                  await api.toggleWatchlist(id);
                  load();
                }}
              />
            ))}
          </div>
        )}
      </section>

      {history.length > 0 && (
        <section className="space-y-4">
          <h2 className="text-2xl font-bold text-white">Continue Watching</h2>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-5">
            {history.map((item) => (
              <MediaCard key={item.movie.id} movie={item.movie} progress={item.progress} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
