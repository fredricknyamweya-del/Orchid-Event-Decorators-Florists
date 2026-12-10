import { useEffect } from "react";

const FOCUSABLE_SELECTOR = [
  "a[href]",
  "button:not([disabled])",
  "input:not([disabled])",
  "select:not([disabled])",
  "textarea:not([disabled])",
  '[tabindex]:not([tabindex="-1"])',
].join(",");

export function useFocusTrap(containerRef, isActive) {
  useEffect(() => {
    const container = containerRef.current;
    if (!isActive || !container) return undefined;

    const previouslyFocused = document.activeElement;
    const getFocusableElements = () =>
      Array.from(container.querySelectorAll(FOCUSABLE_SELECTOR)).filter(
        (element) =>
          element.getClientRects().length > 0 &&
          !element.closest("[inert], [aria-hidden='true']"),
      );

    (getFocusableElements()[0] ?? container).focus();

    const trapTabKey = (event) => {
      if (event.key !== "Tab") return;

      const focusableElements = getFocusableElements();
      if (!focusableElements.length) {
        event.preventDefault();
        container.focus();
        return;
      }

      const firstElement = focusableElements[0];
      const lastElement = focusableElements.at(-1);
      if (!container.contains(document.activeElement)) {
        event.preventDefault();
        (event.shiftKey ? lastElement : firstElement).focus();
      } else if (event.shiftKey && document.activeElement === firstElement) {
        event.preventDefault();
        lastElement.focus();
      } else if (!event.shiftKey && document.activeElement === lastElement) {
        event.preventDefault();
        firstElement.focus();
      }
    };

    const containFocus = (event) => {
      if (!container.contains(event.target)) {
        (getFocusableElements()[0] ?? container).focus();
      }
    };

    document.addEventListener("keydown", trapTabKey);
    document.addEventListener("focusin", containFocus);

    return () => {
      document.removeEventListener("keydown", trapTabKey);
      document.removeEventListener("focusin", containFocus);
      if (
        previouslyFocused instanceof HTMLElement &&
        previouslyFocused.isConnected
      ) {
        previouslyFocused.focus();
      }
    };
  }, [containerRef, isActive]);
}
