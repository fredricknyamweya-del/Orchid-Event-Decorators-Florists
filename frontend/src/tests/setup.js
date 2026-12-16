import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, beforeEach, vi } from "vitest";

const propertyRestorers = [];

function setMockProperty(target, property, value) {
  const originalDescriptor = Object.getOwnPropertyDescriptor(target, property);
  Object.defineProperty(target, property, {
    configurable: true,
    writable: true,
    value,
  });

  propertyRestorers.push(() => {
    if (originalDescriptor) {
      Object.defineProperty(target, property, originalDescriptor);
    } else {
      delete target[property];
    }
  });
}

beforeEach(() => {
  propertyRestorers.length = 0;

  setMockProperty(
    window,
    "matchMedia",
    vi.fn((media) => ({
      matches: false,
      media,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    })),
  );

  setMockProperty(
    globalThis,
    "IntersectionObserver",
    class IntersectionObserverMock {
      observe = vi.fn();
      unobserve = vi.fn();
      disconnect = vi.fn();
      takeRecords = vi.fn(() => []);
    },
  );

  setMockProperty(
    globalThis,
    "ResizeObserver",
    class ResizeObserverMock {
      observe = vi.fn();
      unobserve = vi.fn();
      disconnect = vi.fn();
    },
  );

  setMockProperty(window, "scrollTo", vi.fn());
  setMockProperty(Element.prototype, "scrollIntoView", vi.fn());
  setMockProperty(window, "open", vi.fn());
  setMockProperty(navigator, "clipboard", {
    writeText: vi.fn().mockResolvedValue(undefined),
    readText: vi.fn().mockResolvedValue(""),
  });
  setMockProperty(document, "startViewTransition", vi.fn((callback) => {
    callback?.();
    return {
      finished: Promise.resolve(),
      ready: Promise.resolve(),
      updateCallbackDone: Promise.resolve(),
      skipTransition: vi.fn(),
    };
  }));
});

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
  propertyRestorers.reverse().forEach((restore) => restore());
  window.localStorage.clear();
  window.sessionStorage.clear();
});