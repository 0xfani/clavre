import { HeroAtmosphere } from "./components/hero-atmosphere";
import { HistoricalDemo } from "./components/historical-demo";
import { HowItWorks } from "./components/how-it-works";
import { Icon } from "./components/icons";
import { ClosingLandscape } from "./components/landscapes";
import { SiteFooter } from "./components/site-footer";
import { SiteHeader } from "./components/site-header";

export default function HomePage() {
  return (
    <div className="min-h-screen bg-background font-body text-on-background antialiased selection:bg-lavender/40 selection:text-on-background">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-md focus:top-md focus:z-50 focus:rounded-md focus:bg-primary focus:px-md focus:py-sm focus:font-label focus:text-label-sm focus:text-on-primary focus:outline focus:outline-2 focus:outline-offset-2 focus:outline-focus"
      >
        Skip to main content
      </a>

      <SiteHeader variant="overlay" />

      <main id="main-content">
        <section className="relative overflow-hidden pb-16 pt-[104px] md:pt-[136px] md:pb-[108px]">
          <HeroAtmosphere />

          <div className="relative z-10 mx-auto flex max-w-[1200px] flex-col items-center px-md text-center md:px-xl lg:px-10">
            <h1 className="max-w-[820px] font-h1 text-[40px] leading-[44px] tracking-[-0.02em] text-on-background text-balance min-[365px]:text-[48px] min-[365px]:leading-[52px] md:text-h1 md:leading-[84px]">
              Know when your
              <em className="block pb-1 italic">knowledge changes.</em>
            </h1>

            <p className="mt-lg max-w-[560px] font-lead text-[18px] leading-[28px] text-text-secondary text-pretty">
              Clavre watches the papers you cite and tells your AI agent
              when a new result could change your conclusion.
            </p>

            <div className="mt-xl flex w-full flex-col items-center justify-center gap-[12px] sm:w-auto sm:flex-row">
              <a
                href="/docs/"
                className="inline-flex min-h-[48px] w-full items-center justify-center gap-sm rounded-md bg-primary px-lg py-sm font-label text-label-sm text-on-primary transition-colors duration-150 ease-out hover:bg-secondary active:bg-primary focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus sm:w-auto"
              >
                <span>Connect Clavre</span>
                <Icon name="arrow-up-right" className="h-[18px] w-[18px]" />
              </a>

              <a
                href="#demo"
                className="inline-flex min-h-[44px] items-center justify-center gap-xs rounded-sm px-md font-label text-label-sm text-on-background underline underline-offset-4 decoration-control-border transition-colors duration-150 ease-out hover:text-tertiary hover:decoration-tertiary focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
              >
                <span>See the demo</span>
                <Icon name="arrow-down" className="h-[18px] w-[18px]" />
              </a>
            </div>

            <div
              className="mt-xl flex flex-wrap items-center justify-center gap-sm"
              aria-label="System architecture roles"
            >
              <span className="inline-flex items-center gap-sm rounded-full border border-border bg-surface/85 px-md py-xs font-label text-label-sm text-text-secondary">
                <Icon name="terminal" className="h-[18px] w-[18px]" />
                <span>Hermes · client</span>
              </span>
              <span className="inline-flex items-center gap-sm rounded-full border border-border bg-surface/85 px-md py-xs font-label text-label-sm text-text-secondary">
                <Icon name="hub" className="h-[18px] w-[18px]" />
                <span>Clavre · MCP</span>
              </span>
              <span className="inline-flex items-center gap-sm rounded-full border border-border bg-surface/85 px-md py-xs font-label text-label-sm text-text-secondary">
                <Icon name="folder" className="h-[18px] w-[18px]" />
                <span>Box · notes</span>
              </span>
            </div>
          </div>
        </section>

        <section id="demo" className="scroll-mt-[96px] pb-10 pt-8 md:pb-24 md:pt-12">
          <div className="mx-auto max-w-[1200px] px-md md:px-xl lg:px-10">
            <div className="mx-auto mb-xl max-w-[1040px] text-center md:mb-2xl">
              <h2 className="font-h2 text-h2-mobile text-on-background text-balance md:text-h2">
                One revision changed the ranking.
              </h2>
              <p className="mt-sm font-label text-label-sm text-text-secondary">
                Historical replay · XLNet · MNLI-m development accuracy
              </p>
            </div>

            <HistoricalDemo />
          </div>
        </section>

        <HowItWorks />

        <section className="relative overflow-hidden border-t border-border py-3xl md:py-section">
          <ClosingLandscape />
          <div className="relative z-10 mx-auto flex max-w-[1200px] flex-col items-center px-md text-center md:px-xl lg:px-10">
            <h2 className="font-h2 text-h2-mobile text-on-background text-balance md:text-h2">
              Bring Clavre to Hermes.
            </h2>
            <div className="mt-xl">
              <a
                href="/docs/"
                className="inline-flex min-h-[48px] items-center justify-center gap-sm rounded-md bg-primary px-lg py-sm font-label text-label-sm text-on-primary transition-colors duration-150 ease-out hover:bg-secondary active:bg-primary focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
              >
                <span>Open setup guide</span>
                <Icon name="arrow-up-right" className="h-[18px] w-[18px]" />
              </a>
            </div>
          </div>
        </section>
      </main>

      <SiteFooter variant="landing" />
    </div>
  );
}
