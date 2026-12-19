/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";

const submitReview = vi.hoisted(() => vi.fn());

vi.mock("../api.js", () => ({ api: { submitReview } }));

import ReviewForm from "../components/forms/ReviewForm.jsx";

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe("review form", () => {
  it("persists a review before offering its WhatsApp handoff", async () => {
    submitReview.mockResolvedValue({ id: 12, status: "pending" });
    render(<ReviewForm onClose={vi.fn()} />);

    fireEvent.change(screen.getByLabelText("Your name"), { target: { value: "Amina" } });
    fireEvent.click(screen.getByRole("button", { name: "5 stars" }));
    fireEvent.change(screen.getByLabelText("Your review"), {
      target: { value: "The flowers were beautiful and arrived on time." },
    });
    fireEvent.click(screen.getByRole("button", { name: "Send Review" }));

    await waitFor(() => expect(submitReview).toHaveBeenCalledWith({
      name: "Amina",
      rating: 5,
      comment: "The flowers were beautiful and arrived on time.",
    }));
    const whatsappLink = await screen.findByRole("link", { name: "Open WhatsApp" });
    expect(whatsappLink.href).toContain("https://wa.me/");
    expect(whatsappLink.href).toContain(encodeURIComponent("Amina"));
    expect(screen.getByText(/sent to Orchid for approval/i)).toBeInTheDocument();
  });

  it("does not submit invalid review data", () => {
    render(<ReviewForm onClose={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: "Send Review" }));

    expect(submitReview).not.toHaveBeenCalled();
    expect(screen.getByText("Please enter your name.")).toBeInTheDocument();
  });
});