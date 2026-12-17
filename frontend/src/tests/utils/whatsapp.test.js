import { afterEach, describe, expect, it, vi } from "vitest";
import { business } from "../../data/business.js";
import { buildWhatsAppUrl } from "../../utils/whatsapp.js";

afterEach(() => {
  vi.unstubAllEnvs();
});

describe("buildWhatsAppUrl", () => {
  it("should strip phone punctuation and encode special message characters", () => {
    vi.stubEnv("VITE_WHATSAPP_NUMBER", " +254 (712) 345-678 ");
    const message = "Flowers & joy #1\nKaribu 🌸 café";

    expect(buildWhatsAppUrl(message)).toBe(
      `https://wa.me/254712345678?text=${encodeURIComponent(message)}`,
    );
  });

  it("should use the business default when the environment number is empty", () => {
    vi.stubEnv("VITE_WHATSAPP_NUMBER", "   ");

    expect(buildWhatsAppUrl("Hello")).toBe(
      `https://wa.me/254726794785?text=${encodeURIComponent("Hello")}`,
    );
  });

  it("should report an error when no WhatsApp number is available", () => {
    vi.spyOn(business, "whatsappNumber", "get").mockReturnValue("");

    expect(() => buildWhatsAppUrl("Hello")).toThrow(
      "WhatsApp number is missing. Set VITE_WHATSAPP_NUMBER in frontend/.env before opening WhatsApp.",
    );
  });

  it("should encode a long message without truncating it", () => {
    vi.stubEnv("VITE_WHATSAPP_NUMBER", "254712345678");
    const message = "Orchid & flowers 🌸\n".repeat(500);

    expect(buildWhatsAppUrl(message)).toBe(
      `https://wa.me/254712345678?text=${encodeURIComponent(message)}`,
    );
  });

  it("should reject an empty message", () => {
    expect(() => buildWhatsAppUrl("")).toThrow(
      "A non-empty WhatsApp message is required.",
    );
    expect(() => buildWhatsAppUrl("  \n ")).toThrow(TypeError);
  });

  it("should reject a non-string message", () => {
    expect(() => buildWhatsAppUrl(null)).toThrow(TypeError);
  });
});