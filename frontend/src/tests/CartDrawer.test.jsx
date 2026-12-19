/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import CartDrawer from "../components/shop/CartDrawer.jsx";
import { useCart, CartProvider } from "../context/CartContext.jsx";

const apiMocks = vi.hoisted(() => ({
  deliveryAreas: vi.fn(),
  submitOrder: vi.fn(),
}));

vi.mock("../api.js", () => ({ api: apiMocks }));

function CartControls() {
  const { addItem, openCart } = useCart();

  return (
    <button
      onClick={() => {
        addItem({
          id: "classic-red-roses",
          name: "Classic Red Roses",
          price: 4500,
        });
        addItem({
          id: "classic-red-roses",
          name: "Classic Red Roses",
          price: 4500,
        });
        addItem({
          id: "signature-bouquet",
          name: "Signature Bouquet",
          price: 3200,
        });
        openCart();
      }}
      type="button"
    >
      Open cart
    </button>
  );
}

afterEach(() => {
  cleanup();
  window.localStorage.clear();
  vi.clearAllMocks();
  vi.unstubAllEnvs();
});

describe("CartDrawer order persistence and WhatsApp checkout", () => {
  it("saves the order before offering WhatsApp with its order reference", async () => {
    vi.stubEnv("VITE_WHATSAPP_NUMBER", "254726794785");
    apiMocks.deliveryAreas.mockResolvedValue([{ name: "Westlands", fee_kes: 800 }]);
    apiMocks.submitOrder.mockResolvedValue({
      id: 21,
      public_ref: "OR-2026-000021",
      status: "new",
      subtotal: 12200,
      delivery_fee: 800,
    });

    render(
      <CartProvider>
        <CartControls />
        <CartDrawer />
      </CartProvider>,
    );

    fireEvent.click(screen.getByRole("button", { name: "Open cart" }));
    await screen.findByRole("option", { name: /Westlands/ });
    fireEvent.change(screen.getByLabelText("Delivery area"), {
      target: { value: "Westlands" },
    });
    fireEvent.change(screen.getByLabelText("Your name"), {
      target: { value: "Amina" },
    });
    fireEvent.change(screen.getByLabelText("Phone / WhatsApp"), {
      target: { value: "0712345678" },
    });
    fireEvent.change(screen.getByLabelText("Message for the card"), {
      target: { value: "Happy birthday!" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Save Order & Continue" }));

    await waitFor(() => expect(apiMocks.submitOrder).toHaveBeenCalledWith({
      name: "Amina",
      phone: "0712345678",
      delivery_area: "Westlands",
      card_message: "Happy birthday!",
      items: [
        { id: "classic-red-roses", quantity: 2 },
        { id: "signature-bouquet", quantity: 1 },
      ],
    }));

    const checkoutLink = screen.getByRole("link", {
      name: "Continue on WhatsApp",
    });
    const checkoutUrl = new URL(checkoutLink.href);

    expect(checkoutLink.querySelector('svg[aria-hidden="true"]')).toBeTruthy();
    expect(checkoutUrl.origin + checkoutUrl.pathname).toBe(
      "https://wa.me/254726794785",
    );
    expect(checkoutUrl.searchParams.get("text")).toBe(
      [
        "Hi Orchid Event Planners, I'd like to confirm order OR-2026-000021:",
        "• Classic Red Roses x 2 — KSh 9,000",
        "• Signature Bouquet x 1 — KSh 3,200",
        "Subtotal: KSh 12,200",
        "Delivery area: Westlands",
        "Delivery fee: KSh 800",
        "Customer: Amina",
        "Phone: 0712345678",
        "Card message: Happy birthday!",
      ].join("\n"),
    );
    expect(checkoutLink.target).toBe("_blank");
    expect(checkoutLink.rel).toBe("noopener noreferrer");
  });
});
