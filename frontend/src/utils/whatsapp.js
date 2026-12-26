import { business } from "../data/business.js";

export function buildWhatsAppUrl(message, targetNumber) {
  const phoneNumber = (targetNumber || business.whatsappNumber)?.replace(/\D/g, "");

  if (!phoneNumber) {
    throw new Error(
      "WhatsApp number is missing. Set VITE_WHATSAPP_NUMBER in frontend/.env before opening WhatsApp.",
    );
  }

  if (typeof message !== "string" || message.trim() === "") {
    throw new TypeError("A non-empty WhatsApp message is required.");
  }

  return `https://wa.me/${phoneNumber}?text=${encodeURIComponent(message)}`;
}