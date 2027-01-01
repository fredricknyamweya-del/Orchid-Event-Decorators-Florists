/** @vitest-environment jsdom */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { act, cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import App from "../App.jsx";

const apiMocks = vi.hoisted(() => ({
  login: vi.fn(),
  logout: vi.fn(),
  currentAdmin: vi.fn(),
  products: vi.fn(),
}));

vi.mock("../api.js", () => ({
  api: apiMocks,
  API_BASE_URL: "http://localhost:8000",
  DEMO_AUTH_ENABLED: false,
  SESSION_EXPIRED_EVENT: "orchid-admin-session-expired",
  productImageUrl: (path) => path,
}));

function renderAt(path = "/admin/login") {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

beforeEach(() => {
  window.sessionStorage.clear();
  apiMocks.login.mockReset();
  apiMocks.logout.mockReset().mockResolvedValue({ ok: true });
  apiMocks.currentAdmin.mockReset().mockRejectedValue({ status: 401 });
  apiMocks.products.mockReset().mockResolvedValue([]);
});

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe("admin login and session", () => {
  it("allows the password to be shown and hidden", () => {
    renderAt();
    const password = screen.getByLabelText("Password");

    expect(password).toHaveAttribute("type", "password");
    fireEvent.click(screen.getByRole("button", { name: "Show password" }));
    expect(password).toHaveAttribute("type", "text");
    expect(screen.getByRole("button", { name: "Hide password" })).toHaveAttribute("aria-pressed", "true");

    fireEvent.click(screen.getByRole("button", { name: "Hide password" }));
    expect(password).toHaveAttribute("type", "password");
  });

  it("validates email and password before calling the API", async () => {
    renderAt();
    fireEvent.change(screen.getByLabelText("Email address"), { target: { value: "bad-address" } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "password" } });
    fireEvent.submit(screen.getByRole("button", { name: /sign in to dashboard/i }).closest("form"));

    expect(await screen.findByRole("alert")).toHaveTextContent("Enter a valid email address.");
    expect(apiMocks.login).not.toHaveBeenCalled();
  });

  it("uses cookie login state and opens the catalogue after session verification", async () => {
    apiMocks.login.mockResolvedValue({ ok: true, csrf_token: "csrf-value" });
    apiMocks.currentAdmin.mockResolvedValue({ email: "admin@example.com" });
    renderAt();
    fireEvent.change(screen.getByLabelText("Email address"), { target: { value: " admin@example.com " } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "valid-password" } });
    fireEvent.click(screen.getByRole("button", { name: /sign in to dashboard/i }));

    expect(await screen.findByRole("heading", { name: "Good things, growing." })).toBeInTheDocument();
    await waitFor(() => expect(apiMocks.currentAdmin).toHaveBeenCalledOnce());
    expect(apiMocks.login).toHaveBeenCalledWith("admin@example.com", "valid-password");
    expect(window.sessionStorage.length).toBe(0);
    expect(await screen.findByText("admin@example.com")).toBeInTheDocument();
  });

  it.each([
    ["Incorrect email or password", "Incorrect email or password"],
    ["Too many attempts. Please wait 12 seconds and try again.", "12 seconds"],
    ["Cannot reach the server. Check that the backend is running and try again.", "Cannot reach the server"],
  ])("shows login failure messages: %s", async (message, visibleText) => {
    apiMocks.login.mockRejectedValue(new Error(message));
    renderAt();
    fireEvent.change(screen.getByLabelText("Email address"), { target: { value: "admin@example.com" } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "wrong-password" } });
    fireEvent.click(screen.getByRole("button", { name: /sign in to dashboard/i }));

    expect(await screen.findByRole("alert")).toHaveTextContent(visibleText);
    expect(window.sessionStorage.getItem("orchid-admin-token")).toBeNull();
  });

  it("checks the cookie session on load and clears state when verification fails", async () => {
    apiMocks.currentAdmin.mockRejectedValue(new Error("network unavailable"));
    renderAt("/admin");

    expect(await screen.findByRole("heading", { name: "Welcome back." })).toBeInTheDocument();
    expect(await screen.findByRole("alert")).toHaveTextContent("Unable to verify your session");
    expect(window.sessionStorage.getItem("orchid-admin-token")).toBeNull();
    expect(apiMocks.currentAdmin).toHaveBeenCalledOnce();
  });

  it("routes an admin 401 session-expiry event to login with a message", async () => {
    apiMocks.currentAdmin.mockResolvedValue({ email: "admin@example.com" });
    renderAt("/admin");
    await screen.findByRole("button", { name: /sign out/i });

    act(() => {
      window.dispatchEvent(new CustomEvent("orchid-admin-session-expired", {
        detail: { message: "Session expired. Please sign in again." },
      }));
    });

    expect(await screen.findByRole("heading", { name: "Welcome back." })).toBeInTheDocument();
    expect(await screen.findByRole("alert")).toHaveTextContent("Session expired");
  });

  it("logout clears the token and returns to login", async () => {
    apiMocks.currentAdmin.mockResolvedValue({ email: "admin@example.com" });
    renderAt("/admin");

    fireEvent.click(await screen.findByRole("button", { name: /sign out/i }));
    expect(await screen.findByRole("heading", { name: "Welcome back." })).toBeInTheDocument();
    expect(window.sessionStorage.length).toBe(0);
  });

  it("signs out an inactive admin after 15 minutes", async () => {
    vi.useFakeTimers();
    apiMocks.currentAdmin.mockResolvedValue({ email: "admin@example.com" });
    renderAt("/admin");

    await act(async () => {
      await Promise.resolve();
      await Promise.resolve();
    });
    expect(screen.getByRole("button", { name: /sign out/i })).toBeInTheDocument();

    act(() => vi.advanceTimersByTime(15 * 60 * 1000));

    expect(await screen.findByRole("heading", { name: "Welcome back." })).toBeInTheDocument();
    expect(apiMocks.logout).toHaveBeenCalledOnce();
    vi.useRealTimers();
  });

  it("pauses the inactivity timer while the native image picker is open", async () => {
    vi.useFakeTimers();
    apiMocks.currentAdmin.mockResolvedValue({ email: "admin@example.com" });
    renderAt("/admin");

    await act(async () => {
      await Promise.resolve();
      await Promise.resolve();
    });
    expect(screen.getByRole("button", { name: /sign out/i })).toBeInTheDocument();

    act(() => {
      window.dispatchEvent(new CustomEvent("orchid-admin-file-picker", { detail: { open: true } }));
      vi.advanceTimersByTime(16 * 60 * 1000);
    });
    expect(screen.getByRole("button", { name: /sign out/i })).toBeInTheDocument();

    act(() => {
      window.dispatchEvent(new CustomEvent("orchid-admin-file-picker", { detail: { open: false } }));
      vi.advanceTimersByTime(15 * 60 * 1000);
    });
    expect(await screen.findByRole("heading", { name: "Welcome back." })).toBeInTheDocument();
    vi.useRealTimers();
  });
});
