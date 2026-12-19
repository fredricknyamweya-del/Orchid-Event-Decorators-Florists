/** @vitest-environment jsdom */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { api } from "../api.js";
import { ProductsProvider, fallbackProducts, useProducts } from "../context/ProductsContext.jsx";
import { createProduct } from "./utils/factories.js";

vi.mock("../api.js", () => ({
  api: { products: vi.fn() },
  DEMO_AUTH_ENABLED: false,
  DEMO_TOKEN_PREFIX: "orchid-demo:",
  TOKEN_KEY: "orchid-admin-token",
}));

function CatalogueProbe() {
  const { products, catalogError, hasLiveProducts } = useProducts();
  return (
    <div>
      <output data-testid="products">{JSON.stringify(products)}</output>
      <output data-testid="live">{String(hasLiveProducts)}</output>
      <output data-testid="error">{catalogError}</output>
    </div>
  );
}

function renderProvider() {
  return render(
    <MemoryRouter>
      <ProductsProvider><CatalogueProbe /></ProductsProvider>
    </MemoryRouter>,
  );
}

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
  vi.unstubAllEnvs();
});

describe("ProductsProvider", () => {
  it("replaces fallback products with valid live products", async () => {
    const liveProduct = createProduct({ includes: null });
    api.products.mockResolvedValue([liveProduct]);
    renderProvider();

    await waitFor(() => expect(screen.getByTestId("live")).toHaveTextContent("true"));
    expect(JSON.parse(screen.getByTestId("products").textContent)).toEqual([liveProduct]);
  });

  it("drops invalid products and warns without crashing", async () => {
    const validProduct = createProduct({ includes: null });
    const warn = vi.spyOn(console, "warn").mockImplementation(() => {});
    api.products.mockResolvedValue([
      validProduct,
      createProduct({ id: "INVALID SLUG", includes: null }),
      createProduct({ id: "bad-price", price: 4.5, includes: null }),
      createProduct({ id: "bad-includes", includes: [" "] }),
    ]);
    renderProvider();

    await waitFor(() => expect(screen.getByTestId("live")).toHaveTextContent("true"));
    expect(JSON.parse(screen.getByTestId("products").textContent)).toEqual([validProduct]);
    expect(warn).toHaveBeenCalledTimes(3);
  });

  it("keeps fallback data on API failure and shows a notice only in development", async () => {
    vi.stubEnv("DEV", true);
    api.products.mockRejectedValue(new Error("offline"));
    renderProvider();

    await waitFor(() => expect(screen.getByTestId("error")).toHaveTextContent("offline"));
    expect(JSON.parse(screen.getByTestId("products").textContent)).toEqual(fallbackProducts);
    expect(screen.getByTestId("live")).toHaveTextContent("false");
  });

  it("keeps fallback data on an empty response and suppresses production notices", async () => {
    vi.stubEnv("DEV", false);
    api.products.mockResolvedValue([]);
    renderProvider();

    await waitFor(() => expect(api.products).toHaveBeenCalled());
    expect(JSON.parse(screen.getByTestId("products").textContent)).toEqual(fallbackProducts);
    expect(screen.getByTestId("error")).toBeEmptyDOMElement();
    expect(screen.getByTestId("live")).toHaveTextContent("false");
  });
});
