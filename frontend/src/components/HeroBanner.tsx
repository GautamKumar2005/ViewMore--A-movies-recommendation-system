"use client";

import React from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { Play, Info, Plus, Star } from "lucide-react";
import { MovieSummary, tmdbImg } from "@/lib/api";

interface HeroBannerProps {
  movie: MovieSummary | null;
  onAddWatchlist?: (movieId: number) => void;
  onPlay?: (movieId: number) => void;
}

export default function HeroBanner({ movie, onAddWatchlist, onPlay }: HeroBannerProps) {
  if (!movie) {
    return (
      <div className="relative h-[70vh] sm:h-[76vh] min-h-[460px] sm:min-h-[520px] w-full bg-zinc-900 animate-pulse">
        <div className="absolute inset-0 bg-gradient-to-t from-[#09090d] via-[#09090d]/40 to-transparent" />
      </div>
    );
  }

  const backdrop = tmdbImg(movie.backdrop_path || movie.poster_path, "original");

  return (
    <section className="relative h-[72vh] sm:h-[78vh] min-h-[460px] sm:min-h-[540px] w-full overflow-hidden">
      {backdrop ? (
        <img
          src={backdrop}
          alt={movie.title}
          className="absolute inset-0 w-full h-full object-cover object-center scale-105"
        />
      ) : (
        <div className="absolute inset-0 bg-gradient-to-br from-purple-950 via-zinc-900 to-black" />
      )}

      {/* Cinematic gradients */}
      <div className="absolute inset-0 bg-gradient-to-r from-[#09090d] via-[#09090d]/70 to-transparent" />
      <div className="absolute inset-0 bg-gradient-to-t from-[#09090d] via-transparent to-[#09090d]/50" />

      <div className="relative z-10 max-w-7xl mx-auto h-full px-4 sm:px-8 flex flex-col justify-end pb-16">
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="max-w-2xl space-y-4"
        >
          <div className="flex flex-wrap items-center gap-2">
            <span className="px-2.5 py-1 rounded-full text-xs font-semibold uppercase tracking-wider bg-red-600/90 text-white">
              Featured {movie.media_type === "tv" ? "Series" : "Film"}
            </span>
            <span className="flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium bg-white/10 backdrop-blur-md text-amber-300">
              <Star className="w-3.5 h-3.5 fill-amber-300" />
              {movie.vote_average.toFixed(1)}
            </span>
            {(movie.genres || []).slice(0, 3).map((g) => (
              <span
                key={g}
                className="px-2.5 py-1 rounded-full text-xs font-medium bg-white/10 backdrop-blur-md text-zinc-200"
              >
                {g}
              </span>
            ))}
          </div>

          <h1 className="text-3xl sm:text-5xl lg:text-6xl font-black tracking-tight text-white drop-shadow-lg">
            {movie.title}
          </h1>

          <p className="text-sm sm:text-base text-zinc-300 line-clamp-3 leading-relaxed">
            {movie.overview || "Discover personalized recommendations powered by Viewmore AI."}
          </p>

          <div className="flex flex-wrap items-center gap-2.5 sm:gap-3 pt-2">
            <button
              onClick={() => onPlay?.(movie.id)}
              className="flex-1 sm:flex-initial flex items-center justify-center gap-2 px-5 sm:px-6 py-3 rounded-xl bg-white text-black font-bold text-sm hover:bg-zinc-200 active:scale-95 transition shadow-lg"
            >
              <Play className="w-4 h-4 fill-black" />
              Watch Now
            </button>
            <button
              onClick={() => onAddWatchlist?.(movie.id)}
              className="flex items-center justify-center gap-2 px-4 sm:px-5 py-3 rounded-xl bg-white/15 hover:bg-white/25 active:scale-95 backdrop-blur-md text-white font-semibold text-sm transition"
            >
              <Plus className="w-4 h-4" />
              My List
            </button>
            <Link
              href={`/title/${movie.id}`}
              className="flex items-center justify-center gap-2 px-4 sm:px-5 py-3 rounded-xl bg-purple-600/25 hover:bg-purple-600/40 border border-purple-500/30 backdrop-blur-md text-purple-200 font-semibold text-sm transition"
            >
              <Info className="w-4 h-4" />
              Details
            </Link>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
