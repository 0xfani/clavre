"use client";

import { useEffect, useId, useRef, useState, type RefObject } from "react";
import { Icon } from "./icons";

type CopyButtonProps = {
  text: string;
  label: string;
  copiedLabel?: string;
  tone?: "terminal" | "outline";
  targetRef?: RefObject<HTMLElement | null>;
};

type CopyStatus = "idle" | "copied" | "error";

async function copyText(text: string) {
  if (navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // Fall through to the selection-based clipboard fallback.
    }
  }

  const textarea = document.createElement("textarea");
  textarea.value = text;
  textarea.setAttribute("readonly", "");
  textarea.style.position = "fixed";
  textarea.style.top = "-9999px";
  textarea.style.left = "-9999px";
  document.body.appendChild(textarea);
  textarea.select();

  try {
    return document.execCommand("copy");
  } catch {
    return false;
  } finally {
    textarea.remove();
  }
}

export function CopyButton({
  text,
  label,
  copiedLabel = "Copied",
  tone = "outline",
  targetRef,
}: CopyButtonProps) {
  const [status, setStatus] = useState<CopyStatus>("idle");
  const resetTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const fallbackId = useId();

  useEffect(() => {
    return () => {
      if (resetTimer.current) clearTimeout(resetTimer.current);
    };
  }, []);

  const selectFallbackTarget = () => {
    const target = targetRef?.current;
    if (!target) return;

    const range = document.createRange();
    range.selectNodeContents(target);
    const selection = window.getSelection();
    selection?.removeAllRanges();
    selection?.addRange(range);
    target.focus({ preventScroll: true });
  };

  const handleCopy = async () => {
    if (resetTimer.current) clearTimeout(resetTimer.current);

    const copied = await copyText(text);
    setStatus(copied ? "copied" : "error");

    if (!copied) {
      selectFallbackTarget();
    }

    resetTimer.current = setTimeout(
      () => setStatus("idle"),
      copied ? 2000 : 6000,
    );
  };

  const toneClasses =
    tone === "terminal"
      ? "bg-on-terminal/10 text-on-terminal hover:bg-on-terminal/20"
      : "border border-control-border bg-background text-on-surface hover:bg-surface";

  const statusMessage =
    status === "copied"
      ? `${label.replace(/^Copy /, "")} copied to clipboard.`
      : status === "error"
        ? "Clipboard access was unavailable. The text has been selected so you can copy it manually."
        : "";

  return (
    <div className="shrink-0">
      <button
        type="button"
        onClick={handleCopy}
        aria-describedby={status === "error" ? fallbackId : undefined}
        className={`inline-flex min-h-[44px] items-center justify-center gap-xs rounded-md px-md font-label text-label-sm transition-colors duration-150 ease-out focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus ${toneClasses}`}
      >
        <Icon
          name={status === "copied" ? "check" : "copy"}
          className="h-[18px] w-[18px]"
        />
        <span className="whitespace-nowrap">
          {status === "copied" ? copiedLabel : label}
        </span>
      </button>
      <span role="status" aria-live="polite" className="sr-only">
        {statusMessage}
      </span>
      {status === "error" && (
        <span
          id={fallbackId}
          className={`mt-sm block max-w-[280px] font-label text-label-sm ${
            tone === "terminal" ? "text-peach" : "text-warning"
          }`}
        >
          Select the text and copy it manually.
        </span>
      )}
    </div>
  );
}
