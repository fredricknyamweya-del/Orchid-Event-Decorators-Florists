/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { api } from "../api.js";
import { CartProvider, useCart } from "../context/CartContext.jsx";
import { ProductsProvider } from "../context/ProductsContext.jsx";

vi.mock("../api.js", () => ({
  api: { products: vi.fn() },
  DEMO_AUTH_ENABLED: false,
  DEMO_TOKEN_PREFIX: "orchid-demo:",
  TOKEN_KEY: "orchid-admin-token",
}));

function CartProbe() {
  const { items, subtotal, cartNotice } = useCart();
  return (
    <div>
      <output data-testid="items">{JSON.stringify(items)}</output>
      <output data-testid="subtotal">{subtotal}</output>
      <output role="status">{cartNotice}</output>
    </div>
  );
}

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
  vi.unstubAllEnvs();
  window.localStorage.clear();
});

describe("live catalogue cart reconciliation", () => {
  it("updates prices and removes unavailable saved items after live data loads", async () => {
    vi.stubEnv("DEV", true);
    window.localStorage.setItem("orchid-florist-cart", JSON.stringify({
      items: [
        { id: "live-bouquet", name: "Old name", price: 100, image: "/old.jpg", quantity: 2 },
        { id: "removed-item", name: "Unavailable", price: 300, image: "/gone.jpg", quantity: 1 },
      ],
    }));
    api.products.mockResolvedValue([{
      id: "live-bouquet",
      name: "Live bouquet",
      category: "bouquet",
      price: 400,
      image: "/uploads/live.jpg",
      description: "A bouquet with current data.",
      includes: null,
    }]);

    render(
      <MemoryRouter>
        <ProductsProvider>
          <CartProvider><CartProbe /></CartProvider>
        </ProductsProvider>
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByTestId("subtotal")).toHaveTextContent("800"));
    expect(JSON.parse(screen.getByTestId("items").textContent)).toEqual([{
      id: "live-bouquet",
      name: "Live bouquet",
      price: 400,
      image: "/uploads/live.jpg",
      quantity: 2,
    }]);
    expect(screen.getByRole("status")).toHaveTextContent("1 cart item was removed");
  });
});
