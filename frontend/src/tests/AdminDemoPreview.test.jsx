/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import App from "../App.jsx";

const apiMocks = vi.hoisted(() => ({
  login: vi.fn(),
  currentAdmin: vi.fn().mockResolvedValue({ email: "preview@example.com" }),
  products: vi.fn(),
  createProduct: vi.fn(),
  updateProduct: vi.fn(),
  deleteProduct: vi.fn(),
  uploadImage: vi.fn(),
}));

vi.mock("../api.js", () => ({
  api: apiMocks,
  API_BASE_URL: "http://localhost:8000",
  DEMO_AUTH_ENABLED: true,
  DEMO_TOKEN_PREFIX: "orchid-demo:",
  SESSION_EXPIRED_EVENT: "orchid-admin-session-expired",
  TOKEN_KEY: "orchid-admin-token",
  productImageUrl: (path) => path,
}));

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
  window.sessionStorage.clear();
});

describe("demo admin preview", () => {
  it("shows a preview-only banner and disables catalogue mutations", async () => {
    window.sessionStorage.setItem("orchid-admin-token", "orchid-demo:preview%40example.com");
    render(
      <MemoryRouter initialEntries={["/admin"]}>
        <App />
      </MemoryRouter>,
    );

    expect(await screen.findByText("Preview only: changes are not saved.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /add a product/i })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Edit Classic Red Roses" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Delete Classic Red Roses" })).toBeDisabled();
    expect(apiMocks.products).not.toHaveBeenCalled();
    expect(apiMocks.createProduct).not.toHaveBeenCalled();
    expect(apiMocks.updateProduct).not.toHaveBeenCalled();
    expect(apiMocks.deleteProduct).not.toHaveBeenCalled();
    expect(apiMocks.uploadImage).not.toHaveBeenCalled();
  });
});
