import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";
import { api } from "../api.js";
import { bouquets, giftPackages } from "../data/products.js";

const ProductsContext = createContext(null);
export const fallbackProducts = [
  ...bouquets.map((product) => ({ ...product, category: "bouquet" })),
  ...giftPackages.map((product) => ({ ...product, category: "package" })),
];

export function ProductsProvider({ children }) {
  const [products, setProducts] = useState(fallbackProducts);
  const [catalogError, setCatalogError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  const refreshProducts = useCallback(async (options) => {
    try {
      const result = await api.products(options);
      setProducts(result);
      setCatalogError("");
      setIsLoading(false);
      return result;
    } catch (error) {
      if (!options?.signal?.aborted) {
        setCatalogError(error.message || "Could not load the product catalogue.");
        setIsLoading(false);
      }
      throw error;
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    refreshProducts({ signal: controller.signal }).catch((error) => {
      if (!controller.signal.aborted) {
        setCatalogError(error.message || "Could not load the product catalogue.");
      }
    });
    return () => controller.abort();
  }, [refreshProducts]);

  const value = useMemo(
    () => ({ products, catalogError, isLoading, refreshProducts }),
    [catalogError, isLoading, products, refreshProducts],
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
