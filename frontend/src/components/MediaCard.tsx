"use client";

import React from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { Star, Play, Plus, Sparkles } from "lucide-react";
import { MovieSummary, tmdbImg } from "@/lib/api";

interface MediaCardProps {
  movie: MovieSummary;
  explanation?: string;
  progress?: number;
  onAddWatchlist?: (movieId: number) => void;
}

export default function MediaCard({
  movie,
  explanation,
  progress,
  onAddWatchlist,
}: MediaCardProps) {
  const poster = tmdbImg(movie.poster_path || movie.backdrop_path, "w500");
  const year = movie.release_date ? movie.release_date.slice(0, 4) : "";

  return (
    <motion.div
      whileHover={{ y: -6, scale: 1.03 }}
      transition={{ duration: 0.2 }}
      className="group snap-start relative flex-shrink-0 w-36 sm:w-44 md:w-52 rounded-2xl overflow-hidden bg-[#12121a] border border-white/5 shadow-lg hover:border-purple-500/40 hover:shadow-purple-900/20"
    >
      <Link href={`/title/${movie.id}`} className="block relative aspect-[2/3] w-full overflow-hidden">
        {poster ? (
          <img
            src={poster}
            alt={movie.title}
            loading="lazy"
            className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center bg-gradient-to-br from-zinc-800 to-zinc-950 p-4 text-center">
            <span className="text-sm font-semibold text-zinc-300">{movie.title}</span>
          </div>
        )}

        {/* Top-left touch-friendly watchlist button on mobile */}
        {onAddWatchlist && (
          <button
            type="button"
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              onAddWatchlist(movie.id);
            }}
            className="md:hidden absolute top-2 left-2 p-1.5 rounded-full bg-black/75 backdrop-blur-md text-white active:scale-90 transition"
            aria-label="Toggle Watchlist"
          >
            <Plus className="w-3.5 h-3.5" />
          </button>
        )}

        {/* Top rating badge */}
        <div className="absolute top-2 right-2 flex items-center gap-1 px-2 py-0.5 rounded-full bg-black/75 backdrop-blur-md text-[11px] sm:text-xs font-semibold text-amber-300">
          <Star className="w-3 h-3 fill-amber-300" />
          {movie.vote_average.toFixed(1)}
        </div>

        {/* Hover overlay */}
        <div className="absolute inset-0 bg-gradient-to-t from-black via-black/65 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300 flex flex-col justify-end p-3.5">
          <div className="flex items-center gap-2 mb-2">
            <span className="p-2 rounded-full bg-white text-black shadow">
              <Play className="w-3.5 h-3.5 fill-black" />
            </span>
            {onAddWatchlist && (
              <button
                type="button"
                onClick={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                  onAddWatchlist(movie.id);
                }}
                className="p-2 rounded-full bg-white/20 hover:bg-white/30 text-white backdrop-blur-md transition"
                title="Toggle Watchlist"
              >
                <Plus className="w-3.5 h-3.5" />
              </button>
            )}
          </div>
          <p className="text-xs font-semibold text-white line-clamp-1">{movie.title}</p>
          <p className="text-[11px] text-zinc-400 mt-0.5">
            {year} {movie.genres?.length ? `• ${movie.genres.slice(0, 2).join(", ")}` : ""}
          </p>
        </div>

        {/* Continue watching progress bar */}
        {typeof progress === "number" && progress > 0 && (
          <div className="absolute bottom-0 inset-x-0 h-1 bg-white/20">
            <div
              className="h-full bg-red-600"
              style={{ width: `${Math.min(100, Math.max(5, progress))}%` }}
            />
          </div>
        )}
      </Link>

      {/* Explanation / Title footer */}
      <div className="p-3 space-y-1">
        <Link href={`/title/${movie.id}`} className="block text-sm font-semibold text-zinc-100 truncate hover:text-white">
          {movie.title}
        </Link>
        {explanation ? (
          <div className="flex items-start gap-1 text-[11px] text-purple-300 leading-tight line-clamp-2">
            <Sparkles className="w-3 h-3 mt-0.5 flex-shrink-0 text-purple-400" />
            <span>{explanation}</span>
          </div>
        ) : (
          <p className="text-[11px] text-zinc-400 truncate">
            {(movie.genres || []).slice(0, 2).join(" • ") || (movie.media_type === "tv" ? "TV Series" : "Movie")}
          </p>
        )}
      </div>
    </motion.div>
  );
}
