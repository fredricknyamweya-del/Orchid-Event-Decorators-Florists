export function buildWhatsAppUrl(message) {
  const configuredNumber = import.meta.env.VITE_WHATSAPP_NUMBER;
  const phoneNumber = configuredNumber?.replace(/\D/g, "");

  if (!phoneNumber) {
    throw new Error(
      "VITE_WHATSAPP_NUMBER is missing. Set it in frontend/.env before opening WhatsApp.",
    );
  }

  if (typeof message !== "string" || message.trim() === "") {
    throw new TypeError("A non-empty WhatsApp message is required.");
  }

  return `https://wa.me/${phoneNumber}?text=${encodeURIComponent(message)}`;
}