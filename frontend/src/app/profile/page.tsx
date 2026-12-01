"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Sliders, User, Sparkles } from "lucide-react";
import { api, getToken, RecommendationConfig, UserProfile } from "@/lib/api";

export default function ProfilePage() {
  const router = useRouter();
  const [user, setUser] = useState<UserProfile | null>(null);
  const [config, setConfig] = useState<RecommendationConfig>({
    weight_cf: 0.4,
    weight_content: 0.4,
    weight_popularity: 0.2,
  });
  const [savedMsg, setSavedMsg] = useState<string | null>(null);

  useEffect(() => {
    if (!getToken()) {
      router.push("/auth/login");
      return;
    }
    Promise.all([api.getMe(), api.getRecConfig()])
      .then(([u, c]) => {
        setUser(u);
        setConfig(c);
      })
      .catch(() => router.push("/auth/login"));
  }, [router]);

  const handleSaveWeights = async () => {
    const updated = await api.updateRecConfig(config);
    setConfig(updated);
    setSavedMsg("Hybrid recommendation weights updated!");
    setTimeout(() => setSavedMsg(null), 3000);
  };

  if (!user) {
    return <div className="min-h-screen pt-24 px-8 text-zinc-400">Loading profile...</div>;
  }

  return (
    <div className="min-h-screen pt-24 pb-16 px-4 sm:px-8 max-w-4xl mx-auto space-y-8">
      <div className="rounded-2xl bg-[#12121a] border border-white/10 p-6 flex items-center gap-4">
        <div className="w-16 h-16 rounded-full bg-gradient-to-br from-red-600 to-purple-600 flex items-center justify-center">
          <User className="w-8 h-8 text-white" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-white">{user.username}</h1>
          <p className="text-sm text-zinc-400">{user.email}</p>
          <div className="flex flex-wrap gap-1.5 mt-2">
            {user.preferred_genres.map((g) => (
              <span
                key={g}
                className="px-2.5 py-0.5 rounded-full bg-purple-600/20 text-purple-300 text-xs"
              >
                {g}
              </span>
            ))}
          </div>
        </div>
      </div>

      <div className="rounded-2xl bg-[#12121a] border border-white/10 p-6 space-y-5">
        <div className="flex items-center gap-2">
          <Sliders className="w-5 h-5 text-purple-400" />
          <h2 className="text-lg font-bold text-white">Hybrid Recommendation Engine Weights</h2>
        </div>
        <p className="text-xs text-zinc-400">
          Tune how Viewmore balances Collaborative Filtering (SVD + User/Item CF), Content-Based Similarity (TF-IDF), and Popularity/Recency.
        </p>

        <div className="space-y-4">
          <div>
            <div className="flex justify-between text-xs mb-1">
              <span className="text-zinc-300">Collaborative Filtering (CF + SVD)</span>
              <span className="text-purple-300 font-semibold">{Math.round(config.weight_cf * 100)}%</span>
            </div>
            <input
              type="range"
              min="0"
              max="1"
              step="0.05"
              value={config.weight_cf}
              onChange={(e) => setConfig({ ...config, weight_cf: parseFloat(e.target.value) })}
              className="w-full accent-purple-500"
            />
          </div>

          <div>
            <div className="flex justify-between text-xs mb-1">
              <span className="text-zinc-300">Content-Based Filtering (TF-IDF Cosine)</span>
              <span className="text-red-300 font-semibold">{Math.round(config.weight_content * 100)}%</span>
            </div>
            <input
              type="range"
              min="0"
              max="1"
              step="0.05"
              value={config.weight_content}
              onChange={(e) => setConfig({ ...config, weight_content: parseFloat(e.target.value) })}
              className="w-full accent-red-500"
            />
          </div>

          <div>
            <div className="flex justify-between text-xs mb-1">
              <span className="text-zinc-300">Popularity &amp; Recency</span>
              <span className="text-amber-300 font-semibold">{Math.round(config.weight_popularity * 100)}%</span>
            </div>
            <input
              type="range"
              min="0"
              max="1"
              step="0.05"
              value={config.weight_popularity}
              onChange={(e) => setConfig({ ...config, weight_popularity: parseFloat(e.target.value) })}
              className="w-full accent-amber-500"
            />
          </div>
        </div>

        <div className="flex items-center justify-between pt-2">
          <button
            onClick={() => router.push("/onboarding")}
            className="text-xs text-purple-400 hover:text-purple-300 flex items-center gap-1"
          >
            <Sparkles className="w-3.5 h-3.5" />
            Update Onboarding Preferences
          </button>

          <button
            onClick={handleSaveWeights}
            className="px-5 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 text-white text-sm font-semibold transition"
          >
            Save Weights
          </button>
        </div>

        {savedMsg && <p className="text-xs text-green-400">{savedMsg}</p>}
      </div>
    </div>
  );
}
