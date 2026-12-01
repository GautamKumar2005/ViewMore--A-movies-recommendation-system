"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import HeroBanner from "@/components/HeroBanner";
import MediaRow, { MediaRowItem } from "@/components/MediaRow";
import { api, getToken, MovieSummary } from "@/lib/api";

export default function HomePage() {
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  const [heroMovie, setHeroMovie] = useState<MovieSummary | null>(null);
  const [trending, setTrending] = useState<MediaRowItem[]>([]);
  const [popularMovies, setPopularMovies] = useState<MediaRowItem[]>([]);
  const [popularTv, setPopularTv] = useState<MediaRowItem[]>([]);
  const [forYou, setForYou] = useState<MediaRowItem[]>([]);
  const [becauseWatched, setBecauseWatched] = useState<MediaRowItem[]>([]);
  const [topRated, setTopRated] = useState<MediaRowItem[]>([]);
  const [actionAdventure, setActionAdventure] = useState<MediaRowItem[]>([]);
  const [sciFiFantasy, setSciFiFantasy] = useState<MediaRowItem[]>([]);
  const [continueWatching, setContinueWatching] = useState<MediaRowItem[]>([]);
  const [watchlist, setWatchlist] = useState<MediaRowItem[]>([]);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [
        trendingRes,
        popMoviesRes,
        popTvRes,
        forYouRes,
        becauseRes,
        topRatedRes,
        actionRes,
        sciFiRes,
      ] = await Promise.all([
        api.getTrending("all", 16),
        api.getPopular("movie", 16),
        api.getPopular("tv", 16),
        api.getForYou(16),
        api.getBecauseYouWatched(12),
        api.getTopRated("movie", 16),
        api.getByGenre("Action", 16),
        api.getByGenre("Science Fiction", 16),
      ]);

      setHeroMovie(trendingRes[0] || popMoviesRes[0] || null);
      setTrending(trendingRes.map((m) => ({ movie: m })));
      setPopularMovies(popMoviesRes.map((m) => ({ movie: m })));
      setPopularTv(popTvRes.map((m) => ({ movie: m })));
      setForYou(forYouRes.map((r) => ({ movie: r, explanation: r.explanation })));
      setBecauseWatched(becauseRes.map((r) => ({ movie: r, explanation: r.explanation })));
      setTopRated(topRatedRes.map((m) => ({ movie: m })));
      setActionAdventure(actionRes.map((m) => ({ movie: m })));
      setSciFiFantasy(sciFiRes.map((m) => ({ movie: m })));

      if (getToken()) {
        const [cwRes, wlRes] = await Promise.all([
          api.getContinueWatching().catch(() => []),
          api.getWatchlist().catch(() => []),
        ]);
        setContinueWatching(cwRes.map((c) => ({ movie: c.movie, progress: c.progress })));
        setWatchlist(wlRes.map((m) => ({ movie: m })));
      }
    } catch (err) {
      console.error("Failed to load Viewmore homepage:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleToggleWatchlist = async (movieId: number) => {
    if (!getToken()) {
      router.push("/auth/login");
      return;
    }
    try {
      await api.toggleWatchlist(movieId);
      const wlRes = await api.getWatchlist();
      setWatchlist(wlRes.map((m) => ({ movie: m })));
    } catch (e) {
      console.error(e);
    }
  };

  const handlePlay = async (movieId: number) => {
    if (getToken()) {
      await api.recordWatchHistory(movieId, 35, 5400).catch(() => null);
    }
    router.push(`/title/${movieId}`);
  };

  return (
    <div className="pb-12">
      <HeroBanner
        movie={heroMovie}
        onAddWatchlist={handleToggleWatchlist}
        onPlay={handlePlay}
      />

      <div className="-mt-10 relative z-20 space-y-4">
        <MediaRow
          title="Recommended For You"
          subtitle="Hybrid AI picks tailored to your taste profile"
          items={forYou}
          loading={loading}
          onAddWatchlist={handleToggleWatchlist}
        />

        {continueWatching.length > 0 && (
          <MediaRow
            title="Continue Watching"
            items={continueWatching}
            onAddWatchlist={handleToggleWatchlist}
          />
        )}

        {watchlist.length > 0 && (
          <MediaRow
            title="Your Watchlist"
            items={watchlist}
            onAddWatchlist={handleToggleWatchlist}
          />
        )}

        <MediaRow
          title="Trending Now"
          items={trending}
          loading={loading}
          onAddWatchlist={handleToggleWatchlist}
        />

        <MediaRow
          title="Because You Watched"
          subtitle="Content-based TF-IDF similarity picks"
          items={becauseWatched}
          loading={loading}
          onAddWatchlist={handleToggleWatchlist}
        />

        <MediaRow
          title="Popular Movies"
          items={popularMovies}
          loading={loading}
          onAddWatchlist={handleToggleWatchlist}
        />

        <MediaRow
          title="Popular TV Shows"
          items={popularTv}
          loading={loading}
          onAddWatchlist={handleToggleWatchlist}
        />

        <MediaRow
          title="Top Rated Movies"
          items={topRated}
          loading={loading}
          onAddWatchlist={handleToggleWatchlist}
        />

        <MediaRow
          title="Action & Adventure"
          items={actionAdventure}
          loading={loading}
          onAddWatchlist={handleToggleWatchlist}
        />

        <MediaRow
          title="Sci-Fi & Fantasy"
          items={sciFiFantasy}
          loading={loading}
          onAddWatchlist={handleToggleWatchlist}
        />
      </div>
    </div>
  );
}
