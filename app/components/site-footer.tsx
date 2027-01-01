import { Repository } from "./repository";

type SiteFooterProps = {
  variant?: "landing" | "docs";
};

export function SiteFooter({ variant = "landing" }: SiteFooterProps) {
  return (
    <footer className="border-t border-border bg-background py-xl">
      <div className="mx-auto flex max-w-[1200px] flex-col items-start justify-between gap-md px-md sm:flex-row sm:items-center md:px-xl lg:px-10">
        <a
          href="/"
          className="inline-flex min-h-[44px] items-center rounded-sm font-h1 text-[32px] leading-[36px] text-on-background focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
        >
          clavre
        </a>

        <div className="flex flex-wrap items-center gap-lg">
          {variant === "docs" ? (
            <>
              <a
                href="/"
                className="inline-flex min-h-[44px] items-center rounded-sm font-label text-label-sm text-text-secondary transition-colors hover:text-on-background focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
              >
                Back to Clavre
              </a>
              <a
                href="/#demo"
                className="inline-flex min-h-[44px] items-center rounded-sm font-label text-label-sm text-text-secondary transition-colors hover:text-on-background focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
              >
                See the historical replay
              </a>
            </>
          ) : (
            <>
              <a
                href="/docs/"
                className="inline-flex min-h-[44px] items-center rounded-sm font-label text-label-sm text-text-secondary transition-colors hover:text-on-background focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
              >
                Docs
              </a>
              <Repository className="inline-flex min-h-[44px] items-center gap-xs rounded-sm font-label text-label-sm text-text-secondary" />
            </>
          )}
        </div>
      </div>
    </footer>
  );
}
