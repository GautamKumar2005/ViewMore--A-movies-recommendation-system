"use client";

import React, { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { Play, Plus, Check, Star, Clock, Sparkles } from "lucide-react";
import { api, getToken, MovieDetail, RecommendedMovie, tmdbImg } from "@/lib/api";
import MediaRow from "@/components/MediaRow";

export default function TitleDetailPage() {
  const params = useParams();
  const router = useRouter();
  const movieId = Number(params.id);

  const [movie, setMovie] = useState<MovieDetail | null>(null);
  const [similar, setSimilar] = useState<RecommendedMovie[]>([]);
  const [loading, setLoading] = useState(true);
  const [rating, setRating] = useState<number>(0);

  useEffect(() => {
    if (!movieId) return;
    setLoading(true);
    Promise.all([api.getMovieDetail(movieId), api.getSimilarMovies(movieId, 12)])
      .then(([detail, sim]) => {
        setMovie(detail);
        setRating(detail.user_rating || 0);
        setSimilar(sim);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [movieId]);

  const handleWatchlist = async () => {
    if (!getToken()) {
      router.push("/auth/login");
      return;
    }
    if (!movie) return;
    const res = await api.toggleWatchlist(movie.id);
    setMovie({ ...movie, in_watchlist: res.in_watchlist });
  };

  const handlePlay = async () => {
    if (!getToken()) {
      router.push("/auth/login");
      return;
    }
    if (!movie) return;
    await api.recordWatchHistory(movie.id, 65, (movie.runtime || 120) * 60);
    setMovie({ ...movie, watch_progress: 65 });
  };

  const handleRate = async (stars: number) => {
    if (!getToken()) {
      router.push("/auth/login");
      return;
    }
    if (!movie) return;
    setRating(stars);
    await api.rateMovie(movie.id, stars);
  };

  if (loading || !movie) {
    return (
      <div className="min-h-screen pt-24 px-4 sm:px-8 max-w-7xl mx-auto">
        <div className="h-[50vh] rounded-2xl bg-zinc-900 animate-pulse" />
      </div>
    );
  }

  const backdrop = tmdbImg(movie.backdrop_path || movie.poster_path, "original");
  const poster = tmdbImg(movie.poster_path, "w500");

  return (
    <div className="pb-16">
      <div className="relative min-h-[65vh] w-full overflow-hidden pt-24 pb-12">
        {backdrop && (
          <img
            src={backdrop}
            alt={movie.title}
            className="absolute inset-0 w-full h-full object-cover opacity-40"
          />
        )}
        <div className="absolute inset-0 bg-gradient-to-t from-[#09090d] via-[#09090d]/80 to-[#09090d]/50" />

        <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-8 flex flex-col md:flex-row gap-6 md:gap-8 items-start">
          {poster && (
            <img
              src={poster}
              alt={movie.title}
              className="w-40 sm:w-52 md:w-64 mx-auto md:mx-0 rounded-2xl shadow-2xl border border-white/10 flex-shrink-0"
            />
          )}

          <div className="space-y-4 max-w-3xl">
            <div className="flex flex-wrap items-center gap-2">
              <span className="px-2.5 py-1 rounded-full bg-red-600 text-xs font-bold uppercase text-white">
                {movie.media_type === "tv" ? "TV Series" : "Movie"}
              </span>
              <span className="flex items-center gap-1 px-2.5 py-1 rounded-full bg-white/10 text-xs font-semibold text-amber-300">
                <Star className="w-3.5 h-3.5 fill-amber-300" />
                {movie.vote_average.toFixed(1)}
              </span>
              {movie.runtime && (
                <span className="flex items-center gap-1 px-2.5 py-1 rounded-full bg-white/10 text-xs text-zinc-200">
                  <Clock className="w-3.5 h-3.5" />
                  {movie.runtime} min
                </span>
              )}
              {movie.release_date && (
                <span className="px-2.5 py-1 rounded-full bg-white/10 text-xs text-zinc-300">
                  {movie.release_date.slice(0, 4)}
                </span>
              )}
            </div>

            <h1 className="text-4xl sm:text-5xl font-black text-white">{movie.title}</h1>

            <div className="flex flex-wrap gap-2">
              {movie.genres.map((g) => (
                <span
                  key={g}
                  className="px-3 py-1 rounded-full bg-purple-600/20 border border-purple-500/30 text-xs font-medium text-purple-200"
                >
                  {g}
                </span>
              ))}
            </div>

            <p className="text-zinc-300 text-sm sm:text-base leading-relaxed">{movie.overview}</p>

            {movie.director && (
              <p className="text-xs text-zinc-400">
                <span className="text-zinc-200 font-semibold">Director:</span> {movie.director}
              </p>
            )}
            {movie.cast_names?.length > 0 && (
              <p className="text-xs text-zinc-400">
                <span className="text-zinc-200 font-semibold">Cast:</span>{" "}
                {movie.cast_names.join(", ")}
              </p>
            )}

            <div className="flex flex-wrap items-center gap-3 pt-2">
              <button
                onClick={handlePlay}
                className="flex items-center gap-2 px-6 py-3 rounded-xl bg-white text-black font-bold text-sm hover:bg-zinc-200 transition"
              >
                <Play className="w-4 h-4 fill-black" />
                {movie.watch_progress ? `Resume (${Math.round(movie.watch_progress)}%)` : "Play"}
              </button>

              <button
                onClick={handleWatchlist}
                className="flex items-center gap-2 px-5 py-3 rounded-xl bg-white/15 hover:bg-white/25 text-white font-semibold text-sm transition"
              >
                {movie.in_watchlist ? (
                  <>
                    <Check className="w-4 h-4 text-green-400" />
                    In My List
                  </>
                ) : (
                  <>
                    <Plus className="w-4 h-4" />
                    Add to My List
                  </>
                )}
              </button>

              <div className="flex items-center gap-1 px-4 py-2.5 rounded-xl bg-white/5 border border-white/10">
                <span className="text-xs text-zinc-400 mr-2">Rate:</span>
                {[1, 2, 3, 4, 5].map((s) => (
                  <button
                    key={s}
                    onClick={() => handleRate(s)}
                    className="p-0.5 hover:scale-110 transition"
                    title={`Rate ${s} stars`}
                  >
                    <Star
                      className={`w-4 h-4 ${
                        s <= rating ? "text-amber-400 fill-amber-400" : "text-zinc-600"
                      }`}
                    />
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="mt-6">
        <MediaRow
          title="Similar Titles"
          subtitle="Powered by TF-IDF & Cosine Similarity over genres, overview, cast, keywords & director"
          items={similar.map((s) => ({ movie: s, explanation: s.explanation }))}
        />
      </div>
    </div>
  );
}
