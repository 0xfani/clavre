"use client";

import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { Repository } from "./repository";
import { Icon } from "./icons";

type SiteHeaderProps = {
  variant?: "overlay" | "sticky";
};

export function SiteHeader({ variant = "overlay" }: SiteHeaderProps) {
  const pathname = usePathname();
  const isDocs = pathname === "/docs" || pathname === "/docs/";
  const [menuOpen, setMenuOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const menuButtonRef = useRef<HTMLButtonElement>(null);
  const firstMobileLinkRef = useRef<HTMLAnchorElement>(null);

  const navigation = isDocs
    ? [
        { href: "/#how-it-works", label: "How it works" },
        { href: "/#demo", label: "Demo" },
        { href: "/docs/", label: "Docs", current: true },
      ]
    : [
        { href: "#how-it-works", label: "How it works" },
        { href: "#demo", label: "Demo" },
        { href: "/docs/", label: "Docs", current: false },
      ];

  useEffect(() => {
    const update = () => setScrolled(window.scrollY > 12);
    update();
    window.addEventListener("scroll", update, { passive: true });
    return () => window.removeEventListener("scroll", update);
  }, []);

  useEffect(() => {
    setMenuOpen(false);
  }, [pathname]);

  useEffect(() => {
    if (!menuOpen) return;

    firstMobileLinkRef.current?.focus();

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setMenuOpen(false);
        menuButtonRef.current?.focus();
      }
    };

    document.addEventListener("keydown", handleKeyDown);
    return () => document.removeEventListener("keydown", handleKeyDown);
  }, [menuOpen]);

  useEffect(() => {
    const desktop = window.matchMedia("(min-width: 768px)");
    const handleChange = () => {
      if (desktop.matches) setMenuOpen(false);
    };

    desktop.addEventListener("change", handleChange);
    return () => desktop.removeEventListener("change", handleChange);
  }, []);

  const headerPosition = variant === "overlay" ? "fixed" : "sticky";
  const headerSurface = scrolled
    ? "border-border bg-background/95 backdrop-blur"
    : "border-transparent bg-transparent";

  return (
    <header
      className={`${headerPosition} inset-x-0 top-0 z-40 h-[60px] border-b transition-colors duration-150 ease-out md:h-[72px] ${headerSurface}`}
    >
      <div className="mx-auto flex h-full max-w-[1200px] items-center justify-between gap-md px-md md:px-xl lg:px-10">
        <a
          href="/"
          className="inline-flex min-h-[44px] items-center rounded-sm font-h1 text-[32px] leading-[36px] text-on-background focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
        >
          clavre
        </a>

        <nav aria-label="Primary" className="hidden items-center gap-xl md:flex">
          {navigation.map((item) => (
            <a
              key={item.label}
              href={item.href}
              aria-current={item.current ? "page" : undefined}
              className={`inline-flex min-h-[44px] items-center rounded-sm font-label text-label-sm transition-colors duration-150 ease-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus ${
                item.current
                  ? "text-on-background underline underline-offset-4 decoration-primary"
                  : "text-text-secondary hover:text-on-background"
              }`}
            >
              {item.label}
            </a>
          ))}
        </nav>

        <Repository className="hidden min-h-[44px] items-center gap-xs rounded-sm font-label text-label-sm text-text-secondary md:inline-flex" />

        <button
          ref={menuButtonRef}
          type="button"
          aria-expanded={menuOpen}
          aria-controls="mobile-nav-panel"
          aria-label={menuOpen ? "Close navigation menu" : "Open navigation menu"}
          onClick={() => setMenuOpen((open) => !open)}
          className="inline-flex min-h-[44px] min-w-[44px] items-center justify-center gap-xs rounded-md px-sm text-on-background transition-colors duration-150 ease-out hover:bg-surface/80 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus md:hidden"
        >
          <Icon
            name={menuOpen ? "close" : "menu"}
            className="h-5 w-5"
          />
          <span className="font-label text-label-sm">
            {menuOpen ? "Close" : "Menu"}
          </span>
        </button>
      </div>

      <div
        id="mobile-nav-panel"
        hidden={!menuOpen}
        className="border-b border-border bg-background px-md py-md md:hidden"
      >
        <nav aria-label="Mobile navigation" className="flex flex-col gap-xs">
          {navigation.map((item, index) => (
            <a
              key={item.label}
              ref={index === 0 ? firstMobileLinkRef : undefined}
              href={item.href}
              aria-current={item.current ? "page" : undefined}
              onClick={() => setMenuOpen(false)}
              className={`flex min-h-[44px] items-center rounded-md px-sm font-label text-label-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus ${
                item.current
                  ? "border-l-2 border-l-primary bg-surface text-on-background"
                  : "text-on-background hover:bg-surface"
              }`}
            >
              {item.label}
            </a>
          ))}
          <Repository className="flex min-h-[44px] items-center justify-between rounded-md px-sm font-label text-label-sm text-on-background" />
        </nav>
      </div>
    </header>
  );
}
