import type { Metadata } from "next";
import type { ReactNode } from "react";
import "@fontsource/instrument-serif/latin-400.css";
import "@fontsource/instrument-serif/latin-400-italic.css";
import "@fontsource-variable/inter/index.css";
import "@fontsource-variable/geist-mono/index.css";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: "Clavre — Know when your knowledge changes", template: "%s · Clavre" },
  description: "Clavre is an open-source, self-hosted research agent that helps AI assistants verify research claims, track changes, and preserve evidence through MCP.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://cdn.fontshare.com" crossOrigin="anonymous" />
        <link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=satoshi@400,500,700&display=swap" />
      </head>
      <body>{children}</body>
    </html>
  );
}
