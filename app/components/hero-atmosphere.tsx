"use client";

import { useState } from "react";
import { Icon } from "./icons";
import { useReducedMotion } from "./use-reduced-motion";

export function HeroAtmosphere() {
  const reducedMotion = useReducedMotion();
  const [paused, setPaused] = useState(false);

  return (
    <>
      <div
        className="pointer-events-none absolute inset-0 overflow-hidden"
        aria-hidden="true"
      >
        <svg
          viewBox="0 0 1440 800"
          preserveAspectRatio="xMidYMid slice"
          data-motion={paused ? "paused" : "running"}
          className="hero-landscape-drift h-full w-full object-cover"
        >
          <defs>
            <filter id="hero-soft-blur" x="-15%" y="-15%" width="130%" height="130%">
              <feGaussianBlur stdDeviation="34" />
            </filter>
            <linearGradient id="blush-lavender-grad" x1="0.1" y1="0" x2="0.95" y2="0.7">
              <stop offset="0%" stopColor="#FBCFE8" stopOpacity="0.75" />
              <stop offset="55%" stopColor="#FBCFE8" stopOpacity="0.55" />
              <stop offset="100%" stopColor="#D8B4FE" stopOpacity="0.78" />
            </linearGradient>
            <linearGradient id="peach-flow-grad" x1="0" y1="0.2" x2="0.9" y2="0.8">
              <stop offset="0%" stopColor="#FED7AA" stopOpacity="0.92" />
              <stop offset="60%" stopColor="#FED7AA" stopOpacity="0.55" />
              <stop offset="100%" stopColor="#FBCFE8" stopOpacity="0" />
            </linearGradient>
            <linearGradient id="cyan-crest-grad" x1="0.1" y1="0.9" x2="0.85" y2="0.15">
              <stop offset="0%" stopColor="#A5F3FC" stopOpacity="0.85" />
              <stop offset="55%" stopColor="#A5F3FC" stopOpacity="0.45" />
              <stop offset="100%" stopColor="#FAFAF9" stopOpacity="0" />
            </linearGradient>
            <linearGradient id="lavender-sweep-grad" x1="1" y1="0.2" x2="0.1" y2="0.9">
              <stop offset="0%" stopColor="#D8B4FE" stopOpacity="0.85" />
              <stop offset="55%" stopColor="#FBCFE8" stopOpacity="0.48" />
              <stop offset="100%" stopColor="#FAFAF9" stopOpacity="0" />
            </linearGradient>
            <radialGradient id="ivory-center" cx="0.5" cy="0.46" r="0.38">
              <stop offset="0%" stopColor="#FAFAF9" stopOpacity="0.95" />
              <stop offset="62%" stopColor="#FAFAF9" stopOpacity="0.68" />
              <stop offset="100%" stopColor="#FAFAF9" stopOpacity="0" />
            </radialGradient>
            <linearGradient id="fade-to-bg" x1="0" y1="0.62" x2="0" y2="1">
              <stop offset="0%" stopColor="#FAFAF9" stopOpacity="0" />
              <stop offset="100%" stopColor="#FAFAF9" stopOpacity="1" />
            </linearGradient>
          </defs>

          <rect width="1440" height="800" fill="#FAFAF9" />

          <g filter="url(#hero-soft-blur)">
            <path
              d="M-120,-60 C240,10 560,150 920,90 C1200,45 1380,-20 1560,-50 L1560,320 C1260,260 980,320 660,240 C320,160 60,250 -120,210 Z"
              fill="url(#blush-lavender-grad)"
            />
            <path
              d="M-140,80 C150,110 380,250 490,410 C580,540 390,680 -140,700 Z"
              fill="url(#peach-flow-grad)"
            />
            <path
              d="M-100,530 C160,390 420,440 640,560 C820,655 960,710 1140,800 L-100,800 Z"
              fill="url(#cyan-crest-grad)"
            />
            <path
              d="M1580,60 C1260,130 1030,280 940,440 C860,580 1040,720 1580,780 Z"
              fill="url(#lavender-sweep-grad)"
            />
          </g>

          <rect width="1440" height="800" fill="url(#ivory-center)" />
          <rect width="1440" height="800" fill="url(#fade-to-bg)" />
        </svg>
      </div>

      {!reducedMotion && (
        <div className="hero-motion-control absolute z-20">
          <button
            type="button"
            aria-pressed={paused}
            aria-label={paused ? "Resume background motion" : "Pause background motion"}
            title={paused ? "Resume background motion" : "Pause background motion"}
            onClick={() => setPaused((value) => !value)}
            className="inline-flex h-[44px] w-[44px] items-center justify-center rounded-full border border-border bg-surface/80 text-text-secondary transition-colors duration-150 ease-out hover:bg-surface hover:text-on-background focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
          >
            <Icon name={paused ? "play" : "pause"} className="h-5 w-5" />
          </button>
        </div>
      )}
    </>
  );
}
