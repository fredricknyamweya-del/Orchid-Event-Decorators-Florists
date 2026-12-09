/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { ThemeProvider, useTheme } from "../context/ThemeContext.jsx";

let mediaListeners;
let mediaQuery;

function mockSystemTheme(matches) {
  mediaListeners = new Set();
  mediaQuery = {
    matches,
    addEventListener: (_event, listener) => mediaListeners.add(listener),
    removeEventListener: (_event, listener) => mediaListeners.delete(listener),
  };
  vi.stubGlobal("matchMedia", vi.fn(() => mediaQuery));
}

function changeSystemTheme(matches) {
  mediaQuery.matches = matches;
  for (const listener of mediaListeners) listener({ matches });
}

function ThemeControls() {
  const { theme, toggleTheme } = useTheme();
  return (
    <button onClick={toggleTheme} type="button">
      {theme}
    </button>
  );
}

function renderThemeControls() {
  return render(
    <ThemeProvider>
      <ThemeControls />
    </ThemeProvider>,
  );
}

afterEach(() => {
  cleanup();
  window.localStorage.clear();
  document.documentElement.removeAttribute("data-theme");
  vi.unstubAllGlobals();
});

describe("ThemeContext", () => {
  it("follows system theme changes until a manual choice is made", () => {
    mockSystemTheme(false);
    renderThemeControls();

    expect(screen.getByRole("button").textContent).toBe("light");
    act(() => changeSystemTheme(true));
    expect(screen.getByRole("button").textContent).toBe("dark");

    fireEvent.click(screen.getByRole("button"));
    expect(screen.getByRole("button").textContent).toBe("light");
    expect(window.localStorage.getItem("orchid-theme")).toBe("light");

    act(() => changeSystemTheme(true));
    expect(screen.getByRole("button").textContent).toBe("light");
  });

  it("uses a saved theme instead of the system preference", () => {
    window.localStorage.setItem("orchid-theme", "light");
    mockSystemTheme(true);

    renderThemeControls();

    expect(screen.getByRole("button").textContent).toBe("light");
    expect(document.documentElement.dataset.theme).toBe("light");
  });

  it("applies the selected theme to the document root", () => {
    mockSystemTheme(false);
    renderThemeControls();

    fireEvent.click(screen.getByRole("button"));

    expect(document.documentElement.dataset.theme).toBe("dark");
    expect(window.localStorage.getItem("orchid-theme")).toBe("dark");
  });
});
