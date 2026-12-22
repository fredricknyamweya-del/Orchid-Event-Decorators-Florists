/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";

const submitInquiry = vi.hoisted(() => vi.fn());

vi.mock("../api.js", () => ({ api: { submitInquiry } }));

import InquiryForm from "../components/forms/InquiryForm.jsx";

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe("inquiry form persistence", () => {
  it("saves an inquiry before offering WhatsApp follow-up", async () => {
    submitInquiry.mockResolvedValue({ id: 5, status: "new" });
    render(<InquiryForm />);

    fireEvent.change(screen.getByLabelText("Your name"), { target: { value: "Amina" } });
    fireEvent.change(screen.getByLabelText("Phone / WhatsApp"), { target: { value: "0712345678" } });
    fireEvent.change(screen.getByLabelText("Date needed"), { target: { value: "2099-06-20" } });
    fireEvent.change(screen.getByLabelText("Venue or area"), { target: { value: "Karen" } });
    fireEvent.change(screen.getByLabelText("Occasion"), { target: { value: "Wedding" } });
    fireEvent.change(screen.getByLabelText("Tell us a little more"), {
      target: { value: "We need flowers and table decor for our wedding." },
    });
    fireEvent.click(screen.getByRole("button", { name: "Send Inquiry via WhatsApp" }));

    await waitFor(() => expect(submitInquiry).toHaveBeenCalledWith(expect.objectContaining({
      name: "Amina",
      phone: "0712345678",
      occasion: "Wedding",
      event_date: "2099-06-20",
      venue: "Karen",
    })));
    expect(await screen.findByRole("link", { name: "Open WhatsApp" })).toHaveAttribute("href", expect.stringContaining("https://wa.me/"));
    expect(screen.getByText(/inquiry is saved/i)).toBeInTheDocument();
  });
});