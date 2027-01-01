"use client";

import { useEffect, useState } from "react";

export function useActiveSection(sectionIds: readonly string[]) {
  const firstSection = sectionIds[0] ?? "";
  const lastSection = sectionIds[sectionIds.length - 1] ?? firstSection;
  const [activeSection, setActiveSection] = useState(firstSection);

  useEffect(() => {
    let frame = 0;

    const update = () => {
      frame = 0;
      const headerOffset = 140;
      let currentSection = firstSection;

      for (const id of sectionIds) {
        const section = document.getElementById(id);
        if (section && section.getBoundingClientRect().top <= headerOffset) {
          currentSection = id;
        }
      }

      const atPageEnd =
        window.innerHeight + window.scrollY >=
        document.documentElement.scrollHeight - 4;

      if (atPageEnd) {
        currentSection = lastSection;
      }

      setActiveSection(currentSection);
    };

    const scheduleUpdate = () => {
      if (!frame) {
        frame = window.requestAnimationFrame(update);
      }
    };

    update();
    const initialFrame = window.requestAnimationFrame(update);

    window.addEventListener("scroll", scheduleUpdate, { passive: true });
    window.addEventListener("resize", scheduleUpdate);
    window.addEventListener("hashchange", scheduleUpdate);

    return () => {
      window.cancelAnimationFrame(initialFrame);
      if (frame) window.cancelAnimationFrame(frame);
      window.removeEventListener("scroll", scheduleUpdate);
      window.removeEventListener("resize", scheduleUpdate);
      window.removeEventListener("hashchange", scheduleUpdate);
    };
  }, [sectionIds, firstSection, lastSection]);

  return { activeSection, setActiveSection };
}
