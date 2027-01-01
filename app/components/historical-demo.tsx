"use client";

import { useEffect, useRef, useState } from "react";
import {
  paperVersionOrder,
  paperVersions,
  robertaSource,
  type PaperVersionId,
} from "./example-data";
import { Icon } from "./icons";
import { useReducedMotion } from "./use-reduced-motion";

type ReplayState = "idle" | "running";

export function HistoricalDemo() {
  const reducedMotion = useReducedMotion();
  const [selectedVersion, setSelectedVersion] = useState<PaperVersionId>("v2");
  const [replayState, setReplayState] = useState<ReplayState>("idle");
  const [pulseKey, setPulseKey] = useState(0);
  const [announcement, setAnnouncement] = useState("");
  const replayTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const selected = paperVersions[selectedVersion];

  const stopReplay = () => {
    if (replayTimer.current) {
      clearTimeout(replayTimer.current);
      replayTimer.current = null;
      setAnnouncement("Replay stopped.");
    }
    setReplayState("idle");
  };

  const chooseVersion = (version: PaperVersionId) => {
    stopReplay();
    setSelectedVersion(version);
    setAnnouncement(`XLNet version ${paperVersions[version].label} selected.`);
  };

  const startReplay = () => {
    if (replayState === "running") {
      stopReplay();
      return;
    }

    if (replayTimer.current) {
      clearTimeout(replayTimer.current);
      replayTimer.current = null;
    }

    if (reducedMotion) {
      setSelectedVersion("v2");
      setAnnouncement("Version 2 selected without animation.");
      return;
    }

    setSelectedVersion("v1");
    setReplayState("running");
    setAnnouncement(
      "Replay started. Version 1 is shown; version 2 will be shown in three seconds.",
    );

    replayTimer.current = setTimeout(() => {
      setSelectedVersion("v2");
      setPulseKey((value) => value + 1);
      setReplayState("idle");
      setAnnouncement("Replay complete. Version 2 selected.");
      replayTimer.current = null;
    }, 3000);
  };

  useEffect(() => {
    return () => {
      if (replayTimer.current) clearTimeout(replayTimer.current);
    };
  }, []);

  useEffect(() => {
    if (reducedMotion && replayTimer.current) {
      clearTimeout(replayTimer.current);
      replayTimer.current = null;
      setReplayState("idle");
      setAnnouncement("Replay stopped because reduced motion is enabled.");
    }
  }, [reducedMotion]);

  const replayLabel =
    replayState === "running" ? "Stop" : reducedMotion ? "Show v2" : "Replay";

  return (
    <div className="mx-auto grid max-w-[1040px] grid-cols-1 overflow-hidden rounded-xl border border-border bg-surface shadow-[0_12px_36px_rgba(24,24,27,0.08)] lg:grid-cols-12">
      <div className="flex flex-col justify-between gap-lg border-b border-border/20 bg-terminal p-lg text-on-terminal lg:col-span-5 lg:border-b-0 lg:border-r">
        <div>
          <div className="flex items-center justify-between gap-sm border-b border-on-terminal/15 pb-md">
            <div className="flex items-center gap-sm">
              <Icon name="terminal" className="h-[18px] w-[18px] text-cyan" />
              <span className="font-label text-label-sm text-on-terminal">Hermes</span>
            </div>
            <span className="font-label text-label-sm text-on-terminal/70">
              Example conversation
            </span>
          </div>

          <div className="mt-lg flex flex-col gap-lg" aria-live="polite">
            <div>
              <div className="mb-xs font-code text-code text-on-terminal/65">You</div>
              <p className="select-text font-body text-body-md text-on-terminal text-balance">
                Does RoBERTa still lead XLNet on MNLI-m?
              </p>
            </div>

            <div>
              <div className="mb-xs flex items-center justify-between gap-sm">
                <span className="font-code text-code text-cyan">Clavre</span>
                <span className="font-code text-code text-on-terminal/65">
                  {selected.label} · {selected.table}
                </span>
              </div>
              <p className="select-text font-body text-body-md leading-relaxed text-on-terminal">
                {selectedVersion === "v1" ? (
                  <>
                    In v1, RoBERTa led by <code className="font-code tabular-nums">0.4</code>{" "}
                    percentage points. XLNet reported{" "}
                    <code className="font-code tabular-nums">89.8</code>.
                  </>
                ) : (
                  <>
                    XLNet v2 reports <code className="font-code tabular-nums">90.8</code>.
                    RoBERTa scored <code className="font-code tabular-nums">90.2</code>.
                    That puts XLNet ahead by{" "}
                    <code className="font-code tabular-nums">0.6</code> percentage points.
                  </>
                )}
              </p>
            </div>

            <div className="border-t border-on-terminal/15 pt-md">
              <div className="mb-xs font-code text-code text-on-terminal/65">Follow-up</div>
              <p className="select-text font-body text-body-md text-on-terminal/90">
                Training settings changed. Review the comparison before updating your note.
              </p>
            </div>
          </div>
        </div>

        <div className="border-t border-on-terminal/10 pt-sm text-on-terminal/65">
          <span className="font-code text-code">Historical example · read-only</span>
        </div>
      </div>

      <div className="flex flex-col justify-between gap-lg bg-surface p-lg text-on-surface lg:col-span-7">
        <div>
          <div className="flex flex-wrap items-center justify-between gap-md border-b border-border pb-md">
            <div className="warning-surface inline-flex items-center gap-xs rounded-sm border px-sm py-xs text-warning">
              <Icon name="info" className="h-4 w-4" />
              <span className="font-label text-label-sm">Review needed</span>
            </div>

            <div className="flex flex-wrap items-center gap-sm">
              <div
                role="group"
                aria-label="Select XLNet paper version"
                className="inline-flex items-center rounded-md border border-control-border bg-background p-xs"
              >
                {paperVersionOrder.map((version) => {
                  const active = selectedVersion === version;
                  return (
                    <button
                      key={version}
                      type="button"
                      aria-pressed={active}
                      onClick={() => chooseVersion(version)}
                      className={`min-h-[44px] min-w-[44px] rounded-sm px-md font-label text-label-sm transition-colors duration-150 ease-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus ${
                        active
                          ? "bg-primary text-on-primary"
                          : "text-text-secondary hover:text-on-background"
                      }`}
                    >
                      {version}
                    </button>
                  );
                })}
              </div>

              <button
                type="button"
                onClick={startReplay}
                aria-label={
                  replayState === "running"
                    ? "Stop replay"
                    : reducedMotion
                      ? "Show version 2 without animation"
                      : "Replay the three-second version change"
                }
                className="inline-flex min-h-[44px] items-center gap-xs rounded-md border border-control-border bg-surface px-md text-on-surface transition-colors duration-150 ease-out hover:bg-background focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
              >
                <Icon
                  name={replayState === "running" ? "stop" : "replay"}
                  className="h-[18px] w-[18px]"
                />
                <span className="font-label text-label-sm">{replayLabel}</span>
              </button>
            </div>
          </div>

          <div className="mt-lg flex flex-wrap items-baseline justify-between gap-sm">
            <span className="font-label text-label-sm text-on-surface">
              MNLI-m development accuracy
            </span>
            <span className="font-label text-label-sm text-text-secondary">
              Margin = XLNet minus RoBERTa
            </span>
          </div>

          <div className="mt-md hidden overflow-x-auto rounded-lg border border-border sm:block">
            <table className="w-full border-collapse text-left">
              <thead>
                <tr className="border-b border-border bg-background">
                  <th scope="col" className="px-md py-sm font-label text-label-sm text-text-secondary">
                    Source
                  </th>
                  <th scope="col" className="px-md py-sm text-right font-label text-label-sm text-text-secondary">
                    XLNet
                  </th>
                  <th scope="col" className="px-md py-sm text-right font-label text-label-sm text-text-secondary">
                    RoBERTa
                  </th>
                  <th scope="col" className="px-md py-sm text-right font-label text-label-sm text-text-secondary">
                    Margin
                  </th>
                </tr>
              </thead>
              <tbody>
                {paperVersionOrder.map((version) => {
                  const row = paperVersions[version];
                  const active = selectedVersion === version;
                  return (
                    <tr
                      key={row.id}
                      onClick={() => chooseVersion(row.id)}
                      className={`cursor-pointer border-b border-border transition-colors duration-150 ease-out ${
                        active ? "surface-selected" : "hover:bg-background/70"
                      }`}
                    >
                      <td className="px-md py-[6px]">
                        <button
                          type="button"
                          aria-pressed={active}
                          onClick={(event) => {
                            event.stopPropagation();
                            chooseVersion(row.id);
                          }}
                          className="flex min-h-[44px] items-center gap-sm rounded-sm text-left font-body text-body-md text-on-surface focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
                        >
                          <span>{row.label} · {row.table}</span>
                          {active && (
                            <span className="font-label text-label-sm text-text-secondary">
                              (Selected)
                            </span>
                          )}
                        </button>
                      </td>
                      <td className="px-md py-[6px] text-right font-code text-code tabular-nums">
                        <span
                          key={`xlnet-${row.id}-${pulseKey}`}
                          className={row.id === "v2" && pulseKey > 0 ? "value-changed rounded-sm" : ""}
                        >
                          {row.xlnet}
                        </span>
                      </td>
                      <td className="px-md py-[6px] text-right font-code text-code tabular-nums select-text">
                        {row.roberta}
                      </td>
                      <td className="px-md py-[6px] text-right font-code text-code tabular-nums select-text">
                        <span
                          key={`margin-${row.id}-${pulseKey}`}
                          className={row.id === "v2" && pulseKey > 0 ? "value-changed rounded-sm" : ""}
                        >
                          {row.margin}
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="mt-md flex flex-col gap-sm sm:hidden">
            {paperVersionOrder.map((version) => {
              const row = paperVersions[version];
              const active = selectedVersion === version;
              return (
                <button
                  key={row.id}
                  type="button"
                  aria-pressed={active}
                  onClick={() => chooseVersion(row.id)}
                  className={`w-full rounded-lg border p-md text-left transition-colors duration-150 ease-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus ${
                    active ? "surface-selected border-primary" : "border-border bg-surface"
                  }`}
                >
                  <div className="mb-sm flex flex-wrap items-center justify-between gap-xs">
                    <span className="font-label text-label-sm text-on-surface">
                      {row.label} · {row.table}
                      {active && <span className="text-text-secondary"> (Selected)</span>}
                    </span>
                    <span className="font-code text-code tabular-nums text-text-secondary">
                      Margin {row.margin}
                    </span>
                  </div>
                  <div className="grid grid-cols-2 gap-sm font-code text-code tabular-nums">
                    <div>XLNet: <span className="text-on-surface">{row.xlnet}</span></div>
                    <div>RoBERTa: <span className="text-on-surface">{row.roberta}</span></div>
                  </div>
                </button>
              );
            })}
          </div>

          <p className="mt-md font-body text-label-sm text-text-secondary">
            pp = percentage points. Single-model development scores only; the later
            experiment used different training settings.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-lg border-t border-border pt-md">
          <a
            href={selected.sourceUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex min-h-[44px] items-center gap-xs rounded-sm font-label text-label-sm text-tertiary underline underline-offset-4 hover:opacity-80 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
          >
            <span>Open XLNet source ({selected.label})</span>
            <Icon name="arrow-up-right" className="h-[18px] w-[18px]" />
          </a>
          <a
            href={robertaSource.url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex min-h-[44px] items-center gap-xs rounded-sm font-label text-label-sm text-tertiary underline underline-offset-4 hover:opacity-80 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
          >
            <span>{robertaSource.label}</span>
            <Icon name="arrow-up-right" className="h-[18px] w-[18px]" />
          </a>
        </div>
      </div>

      <span role="status" aria-live="polite" className="sr-only">
        {announcement}
      </span>
    </div>
  );
}
