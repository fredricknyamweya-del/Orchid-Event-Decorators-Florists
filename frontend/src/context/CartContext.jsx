import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useReducer,
  useState,
} from "react";
import { useOptionalProducts } from "./ProductsContext.jsx";

const STORAGE_KEY = "orchid-florist-cart";

export const CartContext = createContext(null);

function isCartItem(item) {
  return (
    item !== null &&
    typeof item === "object" &&
    (typeof item.id === "string" || typeof item.id === "number") &&
    typeof item.name === "string" &&
    Number.isFinite(Number(item.price)) &&
    Number(item.price) >= 0 &&
    Number.isInteger(item.quantity) &&
    item.quantity > 0
  );
}

function loadInitialState() {
  try {
    const storedCart = window.localStorage.getItem(STORAGE_KEY);
    if (!storedCart) return { items: [] };

    const parsedCart = JSON.parse(storedCart);
    if (!parsedCart || !Array.isArray(parsedCart.items)) return { items: [] };

    return { items: parsedCart.items.filter(isCartItem) };
  } catch (error) {
    console.warn("Unable to load the saved cart from localStorage.", error);
    return { items: [] };
  }
}

export function cartReducer(state, action) {
  switch (action.type) {
    case "add": {
      if (!action.item || !isCartItem({ ...action.item, quantity: 1 })) {
        return state;
      }

      const existingItem = state.items.find(
        (item) => item.id === action.item.id,
      );

      return {
        ...state,
        items: existingItem
          ? state.items.map((item) =>
              item.id === action.item.id
                ? { ...item, quantity: item.quantity + 1 }
                : item,
            )
          : [...state.items, { ...action.item, quantity: 1 }],
      };
    }

    case "remove":
      return {
        ...state,
        items: state.items.filter((item) => item.id !== action.id),
      };

    case "setQuantity": {
      if (!Number.isInteger(action.quantity)) return state;

      return {
        ...state,
        items:
          action.quantity <= 0
            ? state.items.filter((item) => item.id !== action.id)
            : state.items.map((item) =>
                item.id === action.id
                  ? { ...item, quantity: action.quantity }
                  : item,
              ),
      };
    }

    case "clear":
      return { ...state, items: [] };

    case "reconcile": {
      const productsById = new Map(action.products.map((product) => [product.id, product]));
      const items = state.items.flatMap((item) => {
        const product = productsById.get(item.id);
        return product
          ? [{ ...item, name: product.name, price: product.price, image: product.image }]
          : [];
      });
      const unchanged = items.length === state.items.length && items.every(
        (item, index) =>
          item.name === state.items[index].name &&
          item.price === state.items[index].price &&
          item.image === state.items[index].image,
      );
      return unchanged ? state : { ...state, items };
    }

    default:
      return state;
  }
}

export function CartProvider({ children }) {
  const productContext = useOptionalProducts();
  const products = productContext?.products || [];
  const hasLiveProducts = productContext?.hasLiveProducts || false;
  const [state, dispatch] = useReducer(cartReducer, undefined, loadInitialState);
  const [isCartOpen, setIsCartOpen] = useState(false);
  const [cartNotice, setCartNotice] = useState("");

  useEffect(() => {
    if (!hasLiveProducts) return;
    const liveIds = new Set(products.map((product) => product.id));
    const removedCount = state.items.filter((item) => !liveIds.has(item.id)).length;
    dispatch({ type: "reconcile", products });
    if (removedCount > 0) {
      setCartNotice(
        `${removedCount} cart item${removedCount === 1 ? " was" : "s were"} removed because ${removedCount === 1 ? "it is" : "they are"} no longer available.`,
      );
    }
  }, [hasLiveProducts, products, state.items]);

  useEffect(() => {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (error) {
      console.warn("Unable to save the cart to localStorage.", error);
    }
  }, [state]);

  const value = useMemo(() => {
    const subtotal = state.items.reduce(
      (total, item) => total + Number(item.price) * item.quantity,
      0,
    );
    const itemCount = state.items.reduce(
      (total, item) => total + item.quantity,
      0,
    );

    return {
      items: state.items,
      subtotal,
      itemCount,
      cartNotice,
      clearCartNotice: () => setCartNotice(""),
      isCartOpen,
      openCart: () => setIsCartOpen(true),
      closeCart: () => setIsCartOpen(false),
      addItem: (item) => dispatch({ type: "add", item }),
      removeItem: (id) => dispatch({ type: "remove", id }),
      changeQuantity: (id, quantity) =>
        dispatch({ type: "setQuantity", id, quantity }),
      clearCart: () => dispatch({ type: "clear" }),
    };
  }, [cartNotice, isCartOpen, state.items]);

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

export function useCart() {
  const context = useContext(CartContext);

  if (!context) {
    throw new Error("useCart must be used within a CartProvider.");
  }

  return context;
}