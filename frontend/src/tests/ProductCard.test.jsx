/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import ProductCard from "../components/shop/ProductCard.jsx";

const product = {
  id: "classic-red-roses",
  name: "Classic Red Roses",
  price: 4500,
  image: "/images/bouquets/classic-red-roses.jpg",
  description: "A classic bouquet of red roses.",
};

afterEach(() => {
  cleanup();
  vi.unstubAllEnvs();
});

describe("ProductCard", () => {
  it("shows product details and adds the product to the cart", () => {
    const onAddToCart = vi.fn();

    render(<ProductCard onAddToCart={onAddToCart} product={product} />);

    expect(screen.getByRole("heading", { name: product.name })).toBeTruthy();
    expect(screen.getByText("KSh 4,500")).toBeTruthy();
    expect(screen.getByText("Same-day delivery")).toBeTruthy();
    expect(
      screen.getByRole("img", { name: `${product.name} floral arrangement` }),
    ).toBeTruthy();

    fireEvent.click(screen.getByRole("button", { name: "Add to Cart" }));
    expect(onAddToCart).toHaveBeenCalledOnce();
    expect(onAddToCart).toHaveBeenCalledWith(product);
    expect(
      screen.getByText(`${product.name} added to cart.`),
    ).toBeTruthy();
  });

  it("builds a WhatsApp order link with a prefilled message", () => {
    vi.stubEnv("VITE_WHATSAPP_NUMBER", "254726794785");

    render(<ProductCard onAddToCart={vi.fn()} product={product} />);

    const orderLink = screen.getByRole("link", {
      name: `Order ${product.name} via WhatsApp in a new tab`,
    });
    const url = new URL(orderLink.getAttribute("href"));

    expect(url.origin + url.pathname).toBe("https://wa.me/254726794785");
    expect(url.searchParams.get("text")).toBe(
      "Hi Orchid Event Planners, I'd like to order: Classic Red Roses (KSh 4,500). Delivery area: ____ .",
    );
    expect(orderLink.getAttribute("target")).toBe("_blank");
    expect(orderLink.getAttribute("rel")).toBe("noopener noreferrer");
  });
});