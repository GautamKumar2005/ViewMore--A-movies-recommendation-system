"use client";

import React, { useRef } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import MediaCard from "./MediaCard";
import { MovieSummary } from "@/lib/api";

export interface MediaRowItem {
  movie: MovieSummary;
  explanation?: string;
  progress?: number;
}

interface MediaRowProps {
  title: string;
  subtitle?: string;
  items: MediaRowItem[];
  loading?: boolean;
  onAddWatchlist?: (movieId: number) => void;
}

export default function MediaRow({
  title,
  subtitle,
  items,
  loading = false,
  onAddWatchlist,
}: MediaRowProps) {
  const rowRef = useRef<HTMLDivElement>(null);

  const scroll = (dir: "left" | "right") => {
    if (!rowRef.current) return;
    const offset = dir === "left" ? -600 : 600;
    rowRef.current.scrollBy({ left: offset, behavior: "smooth" });
  };

  if (!loading && items.length === 0) {
    return null;
  }

  return (
    <section className="space-y-3 py-4">
      <div className="flex items-end justify-between px-4 sm:px-8 max-w-7xl mx-auto">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">{title}</h2>
          {subtitle && <p className="text-xs sm:text-sm text-zinc-400 mt-0.5">{subtitle}</p>}
        </div>
        <div className="hidden sm:flex items-center gap-2">
          <button
            onClick={() => scroll("left")}
            className="p-2 rounded-full bg-white/5 hover:bg-white/15 text-zinc-300 hover:text-white transition"
            aria-label="Scroll left"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <button
            onClick={() => scroll("right")}
            className="p-2 rounded-full bg-white/5 hover:bg-white/15 text-zinc-300 hover:text-white transition"
            aria-label="Scroll right"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>

      <div
        ref={rowRef}
        className="flex gap-3 sm:gap-4 overflow-x-auto snap-x snap-mandatory no-scrollbar px-4 sm:px-8 max-w-7xl mx-auto pb-2"
      >
        {loading
          ? Array.from({ length: 6 }).map((_, idx) => (
              <div
                key={idx}
                className="flex-shrink-0 w-36 sm:w-44 md:w-52 h-64 sm:h-80 rounded-2xl bg-zinc-900 animate-pulse border border-white/5"
              />
            ))
          : items.map((item) => (
              <MediaCard
                key={item.movie.id}
                movie={item.movie}
                explanation={item.explanation}
                progress={item.progress}
                onAddWatchlist={onAddWatchlist}
              />
            ))}
      </div>
    </section>
  );
}
