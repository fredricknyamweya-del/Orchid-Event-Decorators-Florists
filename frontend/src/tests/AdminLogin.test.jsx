/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import App from "../App.jsx";

afterEach(() => {
  cleanup();
  window.sessionStorage.clear();
  vi.unstubAllGlobals();
});

describe("AdminLogin", () => {
  it("opens the dashboard immediately after a local demo sign-in without opening WhatsApp", async () => {
    const openSpy = vi.spyOn(window, "open").mockImplementation(() => null);
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        text: () => Promise.resolve("[]"),
      }),
    );
    render(
      <MemoryRouter initialEntries={["/admin/login"]}>
        <App />
      </MemoryRouter>,
    );

    fireEvent.change(screen.getByLabelText("Email address"), {
      target: { value: "Studio@orchid.co.ke" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "temporary-demo-password" },
    });
    fireEvent.click(screen.getByRole("button", { name: /sign in to dashboard/i }));

    await waitFor(() => {
      expect(window.sessionStorage.getItem("orchid-admin-token")).toBe(
        "orchid-demo:studio%40orchid.co.ke",
      );
      expect(
        screen.getByRole("heading", { name: "Good things, growing." }),
      ).toBeTruthy();
    });
    expect(openSpy).not.toHaveBeenCalled();
  });
});
