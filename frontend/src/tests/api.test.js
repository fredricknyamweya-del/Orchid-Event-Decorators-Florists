/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { api, productImageUrl } from "../api.js";

afterEach(() => {
  window.sessionStorage.clear();
  vi.unstubAllGlobals();
});

describe("api", () => {
  it("uses a local demo session and resolves its admin identity", async () => {
    vi.stubGlobal("fetch", vi.fn());
    const { access_token: token } = await api.login("Admin@orchid.co.ke", "demo");
    window.sessionStorage.setItem("orchid-admin-token", token);

    await expect(api.currentAdmin()).resolves.toEqual({
      email: "admin@orchid.co.ke",
    });
    expect(fetch).not.toHaveBeenCalled();
  });

  it("returns an actionable error when the backend cannot be reached", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));

    await expect(api.products()).rejects.toThrow(
      /check that the backend is running and try again/i,
    );
  });

  it("keeps bundled product images on the frontend origin", () => {
    expect(productImageUrl("/images/bouquets/roses.jpg")).toBe(
      "/images/bouquets/roses.jpg",
    );
    expect(productImageUrl("/uploads/roses.jpg")).toMatch(
      /^http:\/\/localhost:8000\/uploads\/roses.jpg$/,
    );
  });
});
