/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { act, cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { useState } from "react";
import { useActiveSection } from "../hooks/useActiveSection.js";
import { useScrollLock } from "../hooks/useScrollLock.js";

function ScrollLockToggle({ label }) {
  const [locked, setLocked] = useState(true);
  useScrollLock(locked);
  return (
    <button onClick={() => setLocked(false)} type="button">
      Unlock {label}
    </button>
  );
}

function ActiveSectionProbe() {
  return (
    <>
      <p>{useActiveSection(["first-section", "second-section"])}</p>
      <section id="first-section" />
      <section id="second-section" />
    </>
  );
}

afterEach(() => {
  cleanup();
  document.body.style.overflow = "";
  vi.unstubAllGlobals();
});

describe("frontend hooks", () => {
  it("keeps scrolling locked until every active lock is released", () => {
    document.body.style.overflow = "clip";
    render(
      <>
        <ScrollLockToggle label="first" />
        <ScrollLockToggle label="second" />
      </>,
    );

    expect(document.body.style.overflow).toBe("hidden");
    fireEvent.click(screen.getByRole("button", { name: "Unlock first" }));
    expect(document.body.style.overflow).toBe("hidden");
    fireEvent.click(screen.getByRole("button", { name: "Unlock second" }));
    expect(document.body.style.overflow).toBe("clip");
  });

  it("tracks the active section when IntersectionObserver is unavailable", async () => {
    vi.stubGlobal("IntersectionObserver", undefined);
    let firstTop = 100;
    let secondTop = 500;
    vi.stubGlobal("innerHeight", 800);

    render(<ActiveSectionProbe />);
    document.getElementById("first-section").getBoundingClientRect = () => ({
      top: firstTop,
    });
    document.getElementById("second-section").getBoundingClientRect = () => ({
      top: secondTop,
    });
    await waitFor(() => {
      expect(screen.getByText("first-section")).toBeTruthy();
    });

    firstTop = 400;
    secondTop = 100;
    act(() => fireEvent.scroll(window));
    await waitFor(() => {
      expect(screen.getByText("second-section")).toBeTruthy();
    });
  });
});
