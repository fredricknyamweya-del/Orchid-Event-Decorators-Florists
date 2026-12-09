/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import CartDrawer from "../components/shop/CartDrawer.jsx";
import { useCart, CartProvider } from "../context/CartContext.jsx";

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
  vi.unstubAllEnvs();
});

describe("CartDrawer WhatsApp checkout", () => {
  it("creates a WhatsApp message with the complete cart and order details", () => {
    vi.stubEnv("VITE_WHATSAPP_NUMBER", "254726794785");

    render(
      <CartProvider>
        <CartControls />
        <CartDrawer />
      </CartProvider>,
    );

    fireEvent.click(screen.getByRole("button", { name: "Open cart" }));
    fireEvent.change(screen.getByLabelText("Delivery area"), {
      target: { value: "Westlands" },
    });
    fireEvent.change(screen.getByLabelText("Message for the card"), {
      target: { value: "Happy birthday!" },
    });

    const checkoutLink = screen.getByRole("link", {
      name: "Send Order List via WhatsApp",
    });
    const checkoutUrl = new URL(checkoutLink.href);

    expect(checkoutLink.querySelector('svg[aria-hidden="true"]')).toBeTruthy();
    expect(checkoutUrl.origin + checkoutUrl.pathname).toBe(
      "https://wa.me/254726794785",
    );
    expect(checkoutUrl.searchParams.get("text")).toBe(
      [
        "Hi Orchid Event Planners, I'd like to place an order:",
        "• Classic Red Roses x 2 — KSh 9,000",
        "• Signature Bouquet x 1 — KSh 3,200",
        "Subtotal: KSh 12,200",
        "Delivery area: Westlands",
        "Card message: Happy birthday!",
      ].join("\n"),
    );
    expect(checkoutLink.target).toBe("_blank");
    expect(checkoutLink.rel).toBe("noopener noreferrer");
  });
});
