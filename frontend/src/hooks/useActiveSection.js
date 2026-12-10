import { useEffect, useState } from "react";

export function useActiveSection(sectionIds) {
  const [activeSection, setActiveSection] = useState(sectionIds[0] ?? "");
  const sectionKey = sectionIds.join("\u0000");

  useEffect(() => {
    const sections = sectionKey
      .split("\u0000")
      .filter(Boolean)
      .map((id) => document.getElementById(id))
      .filter(Boolean);

    if (!sections.length) return undefined;

    if (typeof IntersectionObserver !== "function") {
      const updateFromScrollPosition = () => {
        const activationPoint = window.innerHeight * 0.35;
        const currentSection = sections
          .filter((section) => section.getBoundingClientRect().top <= activationPoint)
          .at(-1);
        setActiveSection(currentSection?.id ?? sections[0].id);
      };

      const initialUpdateId = window.setTimeout(
        updateFromScrollPosition,
        0,
      );
      window.addEventListener("scroll", updateFromScrollPosition, {
        passive: true,
      });
      window.addEventListener("resize", updateFromScrollPosition);
      return () => {
        window.clearTimeout(initialUpdateId);
        window.removeEventListener("scroll", updateFromScrollPosition);
        window.removeEventListener("resize", updateFromScrollPosition);
      };
    }

    const observer = new IntersectionObserver(
      (entries) => {
        const visibleSections = entries
          .filter((entry) => entry.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio);

        if (visibleSections[0]) {
          setActiveSection(visibleSections[0].target.id);
        }
      },
      {
        rootMargin: "-25% 0px -55% 0px",
        threshold: [0, 0.1, 0.25, 0.5, 0.75],
      },
    );

    sections.forEach((section) => observer.observe(section));
    return () => observer.disconnect();
  }, [sectionKey]);

  return activeSection;
}