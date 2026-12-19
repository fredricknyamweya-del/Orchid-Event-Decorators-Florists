import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";
import { useLocation } from "react-router-dom";
import { api, DEMO_AUTH_ENABLED, DEMO_TOKEN_PREFIX, TOKEN_KEY } from "../api.js";
import { bouquets, giftPackages } from "../data/products.js";

const ProductsContext = createContext(null);
export const fallbackProducts = [
  ...bouquets.map((product) => ({ ...product, category: "bouquet" })),
  ...giftPackages.map((product) => ({ ...product, category: "package" })),
];

export function isValidProduct(product) {
  return (
    product !== null &&
    typeof product === "object" &&
    typeof product.id === "string" &&
    product.id.length >= 2 &&
    product.id.length <= 80 &&
    /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(product.id) &&
    product.id !== "images" &&
    typeof product.name === "string" &&
    product.name.length >= 2 &&
    product.name.length <= 120 &&
    (product.category === "bouquet" || product.category === "package") &&
    Number.isInteger(product.price) &&
    product.price >= 0 &&
    product.price <= 10_000_000 &&
    typeof product.image === "string" &&
    product.image.length >= 1 &&
    product.image.length <= 500 &&
    typeof product.description === "string" &&
    product.description.length >= 2 &&
    product.description.length <= 500 &&
    (product.includes === null ||
      (Array.isArray(product.includes) &&
        product.includes.length <= 12 &&
        product.includes.every(
          (item) => typeof item === "string" && item.trim().length > 0 && item.length <= 120,
        )))
  );
}

export function ProductsProvider({ children }) {
  const { pathname } = useLocation();
  const [products, setProducts] = useState(fallbackProducts);
  const [catalogError, setCatalogError] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [hasLiveProducts, setHasLiveProducts] = useState(false);

  const refreshProducts = useCallback(async (options) => {
    try {
      const result = await api.products(options);
      const validProducts = result.filter((product) => {
        if (isValidProduct(product)) return true;
        console.warn("Dropped invalid product from the API catalogue.", product?.id);
        return false;
      });

      if (validProducts.length > 0) {
        setProducts(validProducts);
        setHasLiveProducts(true);
        setCatalogError("");
      } else {
        setProducts(fallbackProducts);
        setHasLiveProducts(false);
        setCatalogError(
          import.meta.env.DEV
            ? "The live catalogue is empty or invalid. Showing the sample products instead."
            : "",
        );
      }
      setIsLoading(false);
      return validProducts;
    } catch (error) {
      if (!options?.signal?.aborted) {
        setProducts(fallbackProducts);
        setHasLiveProducts(false);
        setCatalogError(
          import.meta.env.DEV
            ? error.message || "Could not load the product catalogue."
            : "",
        );
        setIsLoading(false);
      }
      throw error;
    }
  }, []);

  useEffect(() => {
    const token = window.sessionStorage.getItem(TOKEN_KEY);
    const demoPreview =
      DEMO_AUTH_ENABLED &&
      pathname.startsWith("/admin") &&
      (!token || token.startsWith(DEMO_TOKEN_PREFIX));
    if (demoPreview) {
      setProducts(fallbackProducts);
      setCatalogError("");
      setHasLiveProducts(false);
      setIsLoading(false);
      return undefined;
    }

    const controller = new AbortController();
    refreshProducts({ signal: controller.signal }).catch((error) => {
      if (!controller.signal.aborted) {
        setCatalogError(
          import.meta.env.DEV
            ? error.message || "Could not load the product catalogue."
            : "",
        );
      }
    });
    return () => controller.abort();
  }, [pathname, refreshProducts]);

  const value = useMemo(
    () => ({ products, catalogError, hasLiveProducts, isLoading, refreshProducts }),
    [catalogError, hasLiveProducts, isLoading, products, refreshProducts],
  );
  return (
    <ProductsContext.Provider value={value}>
      {children}
    </ProductsContext.Provider>
  );
}

export function useProducts() {
  const context = useContext(ProductsContext);
  if (!context) throw new Error("useProducts must be used within ProductsProvider.");
  return context;
}

export function useOptionalProducts() {
  return useContext(ProductsContext);
}
