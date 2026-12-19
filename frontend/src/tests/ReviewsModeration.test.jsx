/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";

const apiMocks = vi.hoisted(() => ({
  adminReviews: vi.fn(),
  moderateReview: vi.fn(),
}));

vi.mock("../api.js", () => ({
  api: apiMocks,
  DEMO_AUTH_ENABLED: false,
  DEMO_TOKEN_PREFIX: "orchid-demo:",
  TOKEN_KEY: "orchid-admin-token",
}));

import ReviewsModeration from "../pages/admin/ReviewsModeration.jsx";

afterEach(() => {
  cleanup();
  window.sessionStorage.clear();
  vi.clearAllMocks();
});

describe("review moderation", () => {
  it("publishes a pending review when the admin approves it", async () => {
    const pendingReview = {
      id: 12,
      name: "Amina",
      rating: 5,
      text: "The flowers were beautiful and arrived on time.",
      status: "pending",
      created_at: "2026-12-19T10:00:00+00:00",
    };
    apiMocks.adminReviews.mockResolvedValue([pendingReview]);
    apiMocks.moderateReview.mockResolvedValue({ ...pendingReview, status: "approved" });
    window.sessionStorage.setItem("orchid-admin-token", "backend-jwt");
    render(<ReviewsModeration />);

    expect(await screen.findByText(pendingReview.text)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Approve review by Amina" }));

    await waitFor(() => expect(apiMocks.moderateReview).toHaveBeenCalledWith(12, "approved"));
    expect(await screen.findByText("Published")).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("Review published on the storefront.");
  });
});