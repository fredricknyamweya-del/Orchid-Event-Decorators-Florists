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
const fallbackProducts = [
  ...bouquets.map((product) => ({ ...product, category: "bouquet" })),
  ...giftPackages.map((product) => ({ ...product, category: "package" })),
];

export function ProductsProvider({ children }) {
  const [products, setProducts] = useState(fallbackProducts);
  const [catalogError, setCatalogError] = useState("");

  const refreshProducts = useCallback(async () => {
    try {
      const result = await api.products();
      setProducts(result);
      setCatalogError("");
      return result;
    } catch (error) {
      setCatalogError(error.message);
      throw error;
    }
  }, []);

  useEffect(() => {
    refreshProducts().catch((error) => {
      console.error("Could not load the saved product catalogue.", error);
    });
  }, [refreshProducts]);

  const value = useMemo(
    () => ({ products, catalogError, refreshProducts }),
    [catalogError, products, refreshProducts],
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
