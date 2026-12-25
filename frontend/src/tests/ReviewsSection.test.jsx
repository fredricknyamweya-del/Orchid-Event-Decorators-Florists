/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen, waitFor } from "@testing-library/react";

const listReviews = vi.hoisted(() => vi.fn());

vi.mock("../api.js", () => ({ api: { listReviews } }));

import Reviews from "../components/sections/Reviews.jsx";

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe("public reviews section", () => {
  it("shows only published backend reviews and calculates their average", async () => {
    listReviews.mockResolvedValue([{
      id: 21,
      name: "Amina",
      rating: 4,
      text: "The flowers arrived beautifully arranged and right on time.",
      created_at: "2026-12-19T10:00:00+00:00",
    }]);
    render(<Reviews />);

    expect(await screen.findByText("The flowers arrived beautifully arranged and right on time.")).toBeInTheDocument();
    expect(screen.getByText("4.0")).toBeInTheDocument();
    expect(screen.getByText("1 published review")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Love notes from our customers" })).toBeInTheDocument();
  });

  it("shows a genuine empty state without counting sample testimonials", async () => {
    listReviews.mockResolvedValue([]);
    render(<Reviews />);

    expect(await screen.findByText("No reviews have been published yet.")).toBeInTheDocument();
    expect(screen.getByText("No published ratings yet")).toBeInTheDocument();
    expect(screen.queryByText("5.0")).not.toBeInTheDocument();
  });

  it("surfaces connection failures and retries the backend request", async () => {
    listReviews
      .mockRejectedValueOnce(new Error("Cannot reach the server."))
      .mockResolvedValueOnce([]);
    render(<Reviews />);

    expect(await screen.findByRole("alert")).toHaveTextContent("Cannot reach the server.");
    screen.getByRole("button", { name: "Try again" }).click();
    await waitFor(() => expect(listReviews).toHaveBeenCalledTimes(2));
    expect(await screen.findByText("No reviews have been published yet.")).toBeInTheDocument();
  });
});