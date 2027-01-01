"use client";

import { useRef } from "react";
import { CopyButton } from "../components/copy-button";
import {
  DocsMobileMenu,
  DocsSidebar,
  DocsTableOfContents,
  InlineTableOfContents,
} from "../components/docs-navigation";
import {
  docsTrackingSections,
  paperVersionOrder,
  paperVersions,
  robertaSource,
  samplePrompt,
  setupCommand,
} from "../components/example-data";
import { Icon } from "../components/icons";
import { DocsWash } from "../components/landscapes";
import { SiteFooter } from "../components/site-footer";
import { SiteHeader } from "../components/site-header";
import { useActiveSection } from "../components/use-active-section";

const sectionHeadingClassName =
  "mb-md font-h3 text-[24px] leading-[32px] text-on-background md:text-[28px] md:leading-[36px]";
const sourceLinkClassName =
  "inline-flex min-h-[44px] items-center gap-xs rounded-sm font-label text-label-sm text-tertiary underline underline-offset-4 hover:opacity-80 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus";

export default function DocsPage() {
  const commandRef = useRef<HTMLElement>(null);
  const promptRef = useRef<HTMLParagraphElement>(null);
  const { activeSection, setActiveSection } = useActiveSection(docsTrackingSections);
  const handleNavigate = (sectionId: string) => setActiveSection(sectionId);

  return (
    <div className="relative min-h-screen bg-background font-body text-on-background antialiased selection:bg-lavender/40 selection:text-on-background">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-md focus:top-md focus:z-50 focus:rounded-md focus:bg-primary focus:px-md focus:py-sm focus:font-label focus:text-label-sm focus:text-on-primary focus:outline focus:outline-2 focus:outline-offset-2 focus:outline-focus"
      >
        Skip to main content
      </a>

      <DocsWash />
      <SiteHeader variant="sticky" />

      <div className="relative z-10 mx-auto max-w-[1200px] px-md pb-16 pt-6 md:px-xl md:pb-24 md:pt-8 lg:px-10">
        <DocsMobileMenu activeSection={activeSection} onNavigate={handleNavigate} />

        <div className="grid grid-cols-1 items-start gap-xl lg:grid-cols-[216px_minmax(0,1fr)] lg:gap-10 xl:grid-cols-[216px_minmax(0,1fr)_184px]">
          <DocsSidebar activeSection={activeSection} onNavigate={handleNavigate} />

          <main id="main-content" className="min-w-0 max-w-[680px]">
            <div className="mb-sm font-label text-label-sm text-text-secondary">
              <span>Docs</span>
              <span className="mx-xs" aria-hidden="true">/</span>
              <span>Get started</span>
            </div>

            <h1
              id="connect-clavre"
              className="scroll-mt-[96px] font-h2 text-[32px] leading-[40px] text-on-background text-balance md:text-[40px] md:leading-[48px]"
            >
              Connect Clavre to Hermes
            </h1>

            <p className="mt-md max-w-prose font-lead text-lead text-text-secondary text-pretty">
              Connect the Clavre MCP server to check a claim against its source.
            </p>

            <a
              href="#add-the-server"
              onClick={() => handleNavigate("add-the-server")}
              className="mt-sm inline-flex min-h-[44px] items-center gap-xs rounded-sm font-label text-label-sm text-tertiary underline underline-offset-4 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
            >
              <span>Jump to setup</span>
              <Icon name="arrow-down" className="h-[18px] w-[18px]" />
            </a>

            <InlineTableOfContents
              activeSection={activeSection}
              onNavigate={handleNavigate}
            />

            <div
              role="note"
              aria-label="Setup preview"
              className="warning-surface mt-lg flex items-start gap-sm rounded-md border p-md"
            >
              <Icon name="info" className="mt-xs h-[18px] w-[18px] shrink-0 text-warning" />
              <div>
                <div className="font-label text-label-sm text-warning">Setup preview</div>
                <p className="mt-xs font-body text-body-md text-on-background text-pretty">
                  The server address is a preview. Live access is not yet verified.
                </p>
              </div>
            </div>

            <section id="before-you-start" className="mt-xl scroll-mt-[96px]">
              <h2 className={sectionHeadingClassName}>1. Before you start</h2>
              <p className="max-w-prose font-body text-body-md text-text-secondary text-pretty">
                Have Hermes ready with remote MCP support. You can try the paper
                example first. Connect Box when you want to monitor a saved note.
              </p>

              <div className="mt-md flex items-start gap-sm rounded-md border border-border bg-surface p-md">
                <Icon name="lock" className="mt-xs h-[18px] w-[18px] shrink-0 text-text-secondary" />
                <p className="font-body text-body-md text-text-secondary text-pretty">
                  Keep API keys out of chats and research notes.
                </p>
              </div>
            </section>

            <section id="add-the-server" className="mt-xl scroll-mt-[96px]">
              <h2 className={sectionHeadingClassName}>2. Add the server</h2>
              <p className="max-w-prose font-body text-body-md text-text-secondary text-pretty">
                Once the server is live, run this command and review the requested permissions.
              </p>

              <div className="mt-md overflow-hidden rounded-lg border border-primary bg-terminal text-on-terminal">
                <div className="flex flex-wrap items-center justify-between gap-sm border-b border-on-terminal/15 px-md py-sm">
                  <div className="flex items-center gap-sm">
                    <Icon name="terminal" className="h-[18px] w-[18px] text-cyan" />
                    <span className="whitespace-nowrap font-label text-label-sm text-on-terminal/80">
                      Terminal · Preview
                    </span>
                  </div>
                  <CopyButton
                    text={setupCommand}
                    label="Copy command"
                    copiedLabel="Copied"
                    tone="terminal"
                    targetRef={commandRef}
                  />
                </div>

                <div className="overflow-x-auto px-md py-md">
                  <code
                    ref={commandRef}
                    tabIndex={-1}
                    className="block whitespace-nowrap font-code text-[13px] leading-5 text-on-terminal select-text sm:text-code"
                  >
                    {setupCommand}
                  </code>
                </div>
              </div>

              <p className="mt-md max-w-prose font-body text-body-md text-text-secondary text-pretty">
                After authorization, check that Hermes lists Clavre and its tools. If
                the server is missing, see Troubleshooting.
              </p>

              <div className="mt-sm">
                <a
                  href="https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp"
                  target="_blank"
                  rel="noopener noreferrer"
                  className={sourceLinkClassName}
                >
                  <span>Hermes MCP guide</span>
                  <Icon name="arrow-up-right" className="h-[18px] w-[18px]" />
                </a>
              </div>
            </section>

            <section id="check-a-claim" className="mt-2xl scroll-mt-[96px]">
              <h2 className={sectionHeadingClassName}>3. Check a claim</h2>
              <p className="max-w-prose font-body text-body-md text-text-secondary text-pretty">
                Ask Hermes to compare two versions of the same paper. Start with this
                historical example.
              </p>

              <div className="mt-md flex flex-col items-start justify-between gap-md rounded-lg border border-border bg-surface p-md sm:flex-row">
                <p
                  ref={promptRef}
                  tabIndex={-1}
                  className="select-text font-body text-body-md text-on-surface text-pretty"
                >
                  {samplePrompt}
                </p>
                <CopyButton
                  text={samplePrompt}
                  label="Copy prompt"
                  copiedLabel="Copied"
                  targetRef={promptRef}
                />
              </div>

              <div className="mt-md rounded-lg border border-border bg-surface p-md">
                <div className="mb-md font-label text-label-sm text-text-secondary">
                  Example result · Historical replay
                </div>

                <div className="hidden overflow-x-auto rounded-md border border-border sm:block">
                  <table className="w-full border-collapse text-left">
                    <thead>
                      <tr className="border-b border-border bg-background">
                        <th scope="col" className="px-md py-sm font-label text-label-sm text-text-secondary">
                          Version
                        </th>
                        <th scope="col" className="px-md py-sm text-right font-label text-label-sm text-text-secondary">
                          XLNet
                        </th>
                        <th scope="col" className="px-md py-sm text-right font-label text-label-sm text-text-secondary">
                          RoBERTa
                        </th>
                        <th scope="col" className="px-md py-sm text-right font-label text-label-sm text-text-secondary">
                          XLNet margin
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {paperVersionOrder.map((version) => {
                        const row = paperVersions[version];
                        return (
                          <tr
                            key={row.id}
                            className={`border-b border-border ${row.id === "v2" ? "surface-selected" : ""}`}
                          >
                            <td className="px-md py-sm font-body text-body-md text-on-surface">
                              {row.label}
                            </td>
                            <td className="px-md py-sm text-right font-code text-code tabular-nums select-text">
                              {row.xlnet}
                            </td>
                            <td className="px-md py-sm text-right font-code text-code tabular-nums select-text">
                              {row.roberta}
                            </td>
                            <td className="px-md py-sm text-right font-code text-code tabular-nums select-text">
                              {row.margin}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>

                <div className="flex flex-col gap-sm sm:hidden">
                  {paperVersionOrder.map((version) => {
                    const row = paperVersions[version];
                    return (
                      <div
                        key={row.id}
                        className={`rounded-md border p-sm ${
                          row.id === "v2"
                            ? "surface-selected border-primary"
                            : "border-border bg-background"
                        }`}
                      >
                        <div className="mb-xs flex flex-wrap items-center justify-between gap-xs">
                          <span className="font-label text-label-sm text-on-surface">
                            {row.label}
                          </span>
                          <span className="font-code text-code tabular-nums text-text-secondary">
                            Margin {row.margin}
                          </span>
                        </div>
                        <div className="grid grid-cols-2 gap-sm font-code text-code tabular-nums">
                          <div>XLNet: <span className="text-on-surface">{row.xlnet}</span></div>
                          <div>RoBERTa: <span className="text-on-surface">{row.roberta}</span></div>
                        </div>
                      </div>
                    );
                  })}
                </div>

                <p className="mt-md font-body text-body-md text-text-secondary text-pretty">
                  The lead changes hands. XLNet v2 is ahead by 0.6 percentage points.
                  The training settings changed, so review the comparison before
                  revising your note. (pp = percentage points.)
                </p>

                <div className="mt-md flex flex-wrap items-center gap-lg border-t border-border pt-sm">
                  {paperVersionOrder.map((version) => (
                    <a
                      key={version}
                      href={paperVersions[version].sourceUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className={sourceLinkClassName}
                    >
                      <span>{paperVersions[version].sourceLabel}</span>
                      <Icon name="arrow-up-right" className="h-[18px] w-[18px]" />
                    </a>
                  ))}
                  <a
                    href={robertaSource.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={sourceLinkClassName}
                  >
                    <span>{robertaSource.label}</span>
                    <Icon name="arrow-up-right" className="h-[18px] w-[18px]" />
                  </a>
                </div>
              </div>
            </section>

            <section id="monitor-a-note" className="mt-2xl scroll-mt-[96px]">
              <h2 className={sectionHeadingClassName}>4. Monitor a note</h2>
              <p className="max-w-prose font-body text-body-md text-text-secondary text-pretty">
                Connect Box through the configured Sprites connector. Choose{" "}
                <code className="break-all rounded-sm border border-border bg-surface px-xs py-xs font-code text-[13px] leading-5 text-on-surface sm:text-code">
                  transformer-comparison.md
                </code>{" "}
                and confirm the paper version, model, metric and dataset split.
              </p>

              <div className="mt-md rounded-md border border-border bg-surface p-md">
                <div className="mb-xs font-label text-label-sm text-text-secondary">
                  Sample request
                </div>
                <p className="select-text font-code text-code text-on-surface">
                  Watch this note daily. Flag revisions that change the comparison.
                </p>
              </div>

              <p className="mt-md max-w-prose font-body text-body-md text-text-secondary text-pretty">
                The proposed setup keeps the schedule on a Sprite. Once live access is
                verified, return to Hermes and ask what changed since your last review.
              </p>
            </section>

            <section id="review-changes" className="mt-2xl scroll-mt-[96px]">
              <h2 className={sectionHeadingClassName}>5. Review changes</h2>
              <p className="max-w-prose font-body text-body-md text-text-secondary text-pretty">
                Open both source tables. If the training setup changed, decide whether
                to preserve the original comparison or add a revision.
              </p>

              <div className="mt-md flex flex-col gap-md rounded-lg bg-terminal p-md text-on-terminal">
                <div className="flex items-center justify-between border-b border-on-terminal/15 pb-sm">
                  <span className="font-label text-label-sm text-on-terminal/80">
                    Example responses · Send to Hermes
                  </span>
                </div>

                <div className="flex flex-col gap-sm">
                  <div className="select-text rounded-md border border-on-terminal/15 bg-on-terminal/5 p-sm font-body text-body-md text-on-terminal">
                    “Keep the original version.”
                  </div>
                  <div className="select-text rounded-md border border-on-terminal/15 bg-on-terminal/5 p-sm font-body text-body-md text-on-terminal">
                    “Save a companion note in Box.”
                  </div>
                </div>

                <p className="font-label text-label-sm text-on-terminal/75">
                  Saving needs approval and preserves the original file. The website
                  never writes to Box.
                </p>
              </div>
            </section>

            <section id="troubleshooting" className="mt-2xl scroll-mt-[96px]">
              <h2 className={sectionHeadingClassName}>6. Troubleshooting</h2>

              <div className="divide-y divide-border border-t border-border">
                <details open className="group py-md">
                  <summary className="flex min-h-[44px] cursor-pointer list-none items-center justify-between gap-md rounded-sm font-label text-label-sm text-on-background focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus">
                    <span>Hermes cannot reach Clavre</span>
                    <Icon
                      name="chevron-down"
                      className="h-5 w-5 text-text-secondary transition-transform duration-150 group-open:rotate-180"
                    />
                  </summary>
                  <p className="mt-sm max-w-prose font-body text-body-md text-text-secondary text-pretty">
                    Check the endpoint and deployment status. A preview address may be
                    unavailable.
                  </p>
                </details>

                <details className="group py-md">
                  <summary className="flex min-h-[44px] cursor-pointer list-none items-center justify-between gap-md rounded-sm font-label text-label-sm text-on-background focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus">
                    <span>Box access was declined</span>
                    <Icon
                      name="chevron-down"
                      className="h-5 w-5 text-text-secondary transition-transform duration-150 group-open:rotate-180"
                    />
                  </summary>
                  <p className="mt-sm max-w-prose font-body text-body-md text-text-secondary text-pretty">
                    Review the requested permissions and reconnect only if you agree.
                    Keep the original note unchanged.
                  </p>
                </details>

                <details className="group py-md">
                  <summary className="flex min-h-[44px] cursor-pointer list-none items-center justify-between gap-md rounded-sm font-label text-label-sm text-on-background focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus">
                    <span>The numbers disagree</span>
                    <Icon
                      name="chevron-down"
                      className="h-5 w-5 text-text-secondary transition-transform duration-150 group-open:rotate-180"
                    />
                  </summary>
                  <p className="mt-sm max-w-prose font-body text-body-md text-text-secondary text-pretty">
                    Check the model, metric, dataset split and training settings.
                    Preserve both source links until you can resolve the difference.
                  </p>
                </details>
              </div>
            </section>
          </main>

          <DocsTableOfContents
            activeSection={activeSection}
            onNavigate={handleNavigate}
          />
        </div>
      </div>

      <SiteFooter variant="docs" />
    </div>
  );
}
