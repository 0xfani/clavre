"use client";

import { useEffect, useRef, useState } from "react";
import { docsNavigation, docsTableOfContents } from "./example-data";
import { Icon } from "./icons";

type NavigationProps = {
  activeSection: string;
  onNavigate: (sectionId: string) => void;
};

const linkBase =
  "flex min-h-[44px] items-center rounded-sm font-label text-label-sm transition-colors duration-150 ease-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus";

export function DocsSidebar({ activeSection, onNavigate }: NavigationProps) {
  return (
    <aside className="sticky top-[96px] hidden lg:block" aria-label="Documentation">
      <div className="mb-lg font-label text-label-sm text-on-background">
        Documentation
      </div>
      <nav className="flex flex-col gap-xl">
        {docsNavigation.map((group) => (
          <div key={group.label}>
            <div className="mb-sm font-label text-label-sm text-text-secondary">
              {group.label}
            </div>
            <ul className="flex flex-col gap-xs">
              {group.items.map((item) => {
                const active = item.id === activeSection ||
                  (item.id === "connect-clavre" && ["before-you-start", "add-the-server"].includes(activeSection));
                return (
                  <li key={item.id}>
                    <a
                      href={`#${item.id}`}
                      aria-current={active ? "location" : undefined}
                      onClick={() => onNavigate(item.id)}
                      className={`${linkBase} border-l-2 pl-md pr-sm ${
                        active
                          ? "border-l-primary bg-surface text-on-background"
                          : "border-l-border text-text-secondary hover:border-l-control-border hover:text-on-background"
                      }`}
                    >
                      {item.label}
                    </a>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </nav>
    </aside>
  );
}

export function DocsMobileMenu({ activeSection, onNavigate }: NavigationProps) {
  const [open, setOpen] = useState(false);
  const buttonRef = useRef<HTMLButtonElement>(null);
  const firstLinkRef = useRef<HTMLAnchorElement>(null);

  useEffect(() => {
    if (!open) return;

    firstLinkRef.current?.focus();
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setOpen(false);
        buttonRef.current?.focus();
      }
    };

    document.addEventListener("keydown", handleKeyDown);
    return () => document.removeEventListener("keydown", handleKeyDown);
  }, [open]);

  useEffect(() => {
    const desktop = window.matchMedia("(min-width: 1024px)");
    const handleChange = () => {
      if (desktop.matches) setOpen(false);
    };

    desktop.addEventListener("change", handleChange);
    return () => desktop.removeEventListener("change", handleChange);
  }, []);

  return (
    <div className="mb-lg lg:hidden">
      <button
        ref={buttonRef}
        type="button"
        aria-expanded={open}
        aria-controls="docs-menu-panel"
        onClick={() => setOpen((value) => !value)}
        className="flex min-h-[44px] w-full items-center justify-between rounded-md border border-control-border bg-surface px-md py-sm font-label text-label-sm text-on-surface focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
      >
        <span>Docs menu</span>
        <Icon
          name="chevron-down"
          className={`h-5 w-5 transition-transform duration-150 ${open ? "rotate-180" : ""}`}
        />
      </button>

      <nav
        id="docs-menu-panel"
        hidden={!open}
        aria-label="Documentation sections"
        className="mt-sm flex flex-col gap-md rounded-md border border-border bg-surface p-md"
      >
        {docsNavigation.map((group, groupIndex) => (
          <div key={group.label}>
            <div className="mb-xs font-label text-label-sm text-text-secondary">
              {group.label}
            </div>
            <ul className="flex flex-col gap-xs">
              {group.items.map((item, itemIndex) => {
                const active = item.id === activeSection ||
                  (item.id === "connect-clavre" && ["before-you-start", "add-the-server"].includes(activeSection));
                return (
                  <li key={item.id}>
                    <a
                      ref={
                        groupIndex === 0 && itemIndex === 0
                          ? firstLinkRef
                          : undefined
                      }
                      href={`#${item.id}`}
                      aria-current={active ? "location" : undefined}
                      onClick={() => {
                        onNavigate(item.id);
                        setOpen(false);
                      }}
                      className={`${linkBase} border-l-2 pl-sm ${
                        active
                          ? "border-l-primary bg-background text-on-background"
                          : "border-l-transparent text-text-secondary hover:text-on-background"
                      }`}
                    >
                      {item.label}
                    </a>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </nav>
    </div>
  );
}

export function InlineTableOfContents({
  activeSection,
  onNavigate,
}: NavigationProps) {
  return (
    <details className="group mt-lg rounded-md border border-border bg-surface xl:hidden">
      <summary className="flex min-h-[44px] cursor-pointer list-none items-center justify-between rounded-md px-md py-sm font-label text-label-sm text-on-surface focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus">
        <span>On this page</span>
        <Icon name="chevron-down" className="h-5 w-5 transition-transform duration-150 group-open:rotate-180" />
      </summary>
      <ul className="flex flex-col gap-xs border-t border-border px-md pb-md pt-xs">
        {docsTableOfContents.map((section) => {
          const active = section.id === activeSection;
          return (
            <li key={section.id}>
              <a
                href={`#${section.id}`}
                aria-current={active ? "location" : undefined}
                onClick={() => onNavigate(section.id)}
                className={`flex min-h-[44px] items-center rounded-sm font-label text-label-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus ${
                  active
                    ? "text-tertiary underline underline-offset-4"
                    : "text-text-secondary hover:text-on-background"
                }`}
              >
                {section.label}
              </a>
            </li>
          );
        })}
      </ul>
    </details>
  );
}

export function DocsTableOfContents({
  activeSection,
  onNavigate,
}: NavigationProps) {
  return (
    <aside
      className="sticky top-[96px] hidden xl:block"
      aria-label="On this page"
    >
      <div className="mb-md font-label text-label-sm text-on-background">
        On this page
      </div>
      <ul className="flex flex-col gap-sm">
        {docsTableOfContents.map((section) => {
          const active = section.id === activeSection;
          return (
            <li key={section.id}>
              <a
                href={`#${section.id}`}
                aria-current={active ? "location" : undefined}
                onClick={() => onNavigate(section.id)}
                className={`${linkBase} py-xs ${
                  active
                    ? "text-tertiary underline underline-offset-4"
                    : "text-text-secondary hover:text-on-background"
                }`}
              >
                {section.label}
              </a>
            </li>
          );
        })}
      </ul>
    </aside>
  );
}
