export function ClosingLandscape() {
  return (
    <div
      className="pointer-events-none absolute inset-0 overflow-hidden"
      aria-hidden="true"
    >
      <svg
        viewBox="0 0 1440 360"
        preserveAspectRatio="xMidYMid slice"
        className="h-full w-full object-cover"
      >
        <defs>
          <filter id="closing-soft-blur" x="-15%" y="-15%" width="130%" height="130%">
            <feGaussianBlur stdDeviation="28" />
          </filter>
          <linearGradient id="closing-peach" x1="0" y1="0.3" x2="0.8" y2="1">
            <stop offset="0%" stopColor="#FED7AA" stopOpacity="0.75" />
            <stop offset="100%" stopColor="#FBCFE8" stopOpacity="0" />
          </linearGradient>
          <linearGradient id="closing-lavender" x1="1" y1="0.2" x2="0.2" y2="1">
            <stop offset="0%" stopColor="#D8B4FE" stopOpacity="0.75" />
            <stop offset="100%" stopColor="#FBCFE8" stopOpacity="0" />
          </linearGradient>
          <linearGradient id="closing-cyan" x1="0.2" y1="1" x2="0.8" y2="0.2">
            <stop offset="0%" stopColor="#A5F3FC" stopOpacity="0.65" />
            <stop offset="100%" stopColor="#FAFAF9" stopOpacity="0" />
          </linearGradient>
          <radialGradient id="closing-ivory" cx="0.5" cy="0.5" r="0.45">
            <stop offset="0%" stopColor="#FAFAF9" stopOpacity="0.95" />
            <stop offset="100%" stopColor="#FAFAF9" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect width="1440" height="360" fill="#FAFAF9" />
        <g filter="url(#closing-soft-blur)">
          <path
            d="M-100,80 C180,20 380,170 580,360 L-100,360 Z"
            fill="url(#closing-peach)"
          />
          <path
            d="M860,360 C1040,150 1250,40 1540,100 L1540,360 Z"
            fill="url(#closing-lavender)"
          />
          <path
            d="M160,360 C340,240 540,260 760,360 Z"
            fill="url(#closing-cyan)"
          />
        </g>
        <rect width="1440" height="360" fill="url(#closing-ivory)" />
      </svg>
    </div>
  );
}

export function DocsWash() {
  return (
    <div
      className="pointer-events-none absolute inset-x-0 top-0 h-[220px] overflow-hidden"
      aria-hidden="true"
    >
      <svg
        viewBox="0 0 1440 220"
        preserveAspectRatio="xMidYMid slice"
        className="h-full w-full object-cover"
      >
        <defs>
          <filter id="docs-wash-soft-blur" x="-15%" y="-15%" width="130%" height="130%">
            <feGaussianBlur stdDeviation="24" />
          </filter>
          <linearGradient id="docs-wash-fade" x1="0" y1="0.2" x2="0" y2="1">
            <stop offset="0%" stopColor="#FAFAF9" stopOpacity="0" />
            <stop offset="100%" stopColor="#FAFAF9" stopOpacity="1" />
          </linearGradient>
        </defs>
        <rect width="1440" height="220" fill="#FAFAF9" />
        <g filter="url(#docs-wash-soft-blur)">
          <path
            d="M-60,-20 C240,10 520,90 880,60 C1180,35 1360,-10 1500,-20 L1500,150 C1200,120 900,160 560,120 C240,80 40,130 -60,100 Z"
            fill="#FBCFE8"
            fillOpacity="0.4"
          />
          <path
            d="M-80,20 C140,40 320,120 440,200 L-80,200 Z"
            fill="#FED7AA"
            fillOpacity="0.45"
          />
          <path
            d="M100,200 C280,130 520,150 720,210 L100,210 Z"
            fill="#A5F3FC"
            fillOpacity="0.35"
          />
          <path
            d="M1520,10 C1260,50 1060,120 960,200 L1520,200 Z"
            fill="#D8B4FE"
            fillOpacity="0.4"
          />
        </g>
        <rect width="1440" height="220" fill="url(#docs-wash-fade)" />
      </svg>
    </div>
  );
}
