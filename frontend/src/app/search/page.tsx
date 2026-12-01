"use client";

import React, { useState } from "react";
import { Search as SearchIcon } from "lucide-react";
import MediaCard from "@/components/MediaCard";
import { api, MovieSummary } from "@/lib/api";

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<MovieSummary[]>([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setSearched(true);
    try {
      const data = await api.searchMovies(query.trim());
      setResults(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen pt-24 pb-16 px-4 sm:px-8 max-w-7xl mx-auto space-y-8">
      <div className="max-w-2xl space-y-3">
        <h1 className="text-3xl font-black text-white">Search Viewmore</h1>
        <form onSubmit={handleSearch} className="flex gap-2">
          <div className="relative flex-1">
            <SearchIcon className="w-4 h-4 text-zinc-500 absolute left-4 top-3.5" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search movies, TV shows, sci-fi, Nolan..."
              className="w-full pl-11 pr-4 py-3 rounded-xl bg-[#12121a] border border-white/10 text-sm text-white placeholder-zinc-500 focus:outline-none focus:border-purple-500"
            />
          </div>
          <button
            type="submit"
            className="px-6 py-3 rounded-xl bg-red-600 hover:bg-red-500 text-white font-semibold text-sm transition"
          >
            Search
          </button>
        </form>
      </div>

      {loading ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-5">
          {Array.from({ length: 8 }).map((_, i) => (
            <div key={i} className="h-80 rounded-2xl bg-zinc-900 animate-pulse" />
          ))}
        </div>
      ) : searched && results.length === 0 ? (
        <p className="text-sm text-zinc-400">No results found for &quot;{query}&quot;.</p>
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-5">
          {results.map((m) => (
            <MediaCard key={m.id} movie={m} />
          ))}
        </div>
      )}
    </div>
  );
}
