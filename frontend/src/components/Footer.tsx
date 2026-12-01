import React from "react";

export default function Footer() {
  return (
    <footer className="border-t border-white/10 bg-[#07070a] mt-16">
      <div className="max-w-7xl mx-auto px-4 sm:px-8 py-10 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-zinc-500">
        <div className="flex items-center gap-2">
          <span className="font-bold text-zinc-300">Viewmore</span>
          <span>• Personalized Movie &amp; TV Discovery Platform</span>
        </div>
        <p className="text-center sm:text-right">
          This product uses the TMDB API but is not endorsed or certified by TMDB.
        </p>
      </div>
    </footer>
  );
}
