import { describe, expect, it } from "vitest";
import { cartReducer } from "../context/CartContext.jsx";

const roseBouquet = {
  id: "classic-red-roses",
  name: "Classic Red Roses",
  price: 4500,
};

describe("cartReducer", () => {
  it("adds a product and increments its quantity when added again", () => {
    const initialState = { items: [] };
    const oneItem = cartReducer(initialState, {
      type: "add",
      item: roseBouquet,
    });
    const twoItems = cartReducer(oneItem, {
      type: "add",
      item: roseBouquet,
    });

    expect(oneItem.items).toEqual([{ ...roseBouquet, quantity: 1 }]);
    expect(twoItems.items).toEqual([{ ...roseBouquet, quantity: 2 }]);
  });

  it("updates quantity and removes an item when quantity reaches zero", () => {
    const initialState = {
      items: [{ ...roseBouquet, quantity: 2 }],
    };
    const changedState = cartReducer(initialState, {
      type: "setQuantity",
      id: roseBouquet.id,
      quantity: 3,
    });
    const removedState = cartReducer(changedState, {
      type: "setQuantity",
      id: roseBouquet.id,
      quantity: 0,
    });

    expect(changedState.items[0].quantity).toBe(3);
    expect(removedState.items).toEqual([]);
  });

  it("removes a product and clears the cart", () => {
    const initialState = {
      items: [{ ...roseBouquet, quantity: 1 }],
    };
    const removedState = cartReducer(initialState, {
      type: "remove",
      id: roseBouquet.id,
    });
    const clearedState = cartReducer(initialState, { type: "clear" });

    expect(removedState.items).toEqual([]);
    expect(clearedState.items).toEqual([]);
  });

  it("does not add an invalid product", () => {
    const initialState = { items: [] };

    expect(
      cartReducer(initialState, {
        type: "add",
        item: { id: "invalid", name: "Invalid product", price: -1 },
      }),
    ).toBe(initialState);
  });

  it("reconciles item details by id and removes unavailable products", () => {
    const initialState = {
      items: [
        { ...roseBouquet, image: "/old.jpg", quantity: 2 },
        { id: "removed-product", name: "Removed", price: 200, image: "/gone.jpg", quantity: 1 },
      ],
    };

    const reconciled = cartReducer(initialState, {
      type: "reconcile",
      products: [{
        id: roseBouquet.id,
        name: "Updated Roses",
        price: 5000,
        image: "/uploads/new.jpg",
      }],
    });

    expect(reconciled.items).toEqual([{
      id: roseBouquet.id,
      name: "Updated Roses",
      price: 5000,
      image: "/uploads/new.jpg",
      quantity: 2,
    }]);
  });
});