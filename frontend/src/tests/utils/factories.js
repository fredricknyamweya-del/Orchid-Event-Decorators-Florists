export function createProduct(overrides = {}) {
  return {
    id: "classic-red-roses",
    name: "Classic Red Roses",
    price: 4500,
    image: "/images/bouquets/classic-red-roses.jpg",
    description: "A timeless gathering of richly coloured red roses.",
    category: "bouquet",
    ...overrides,
  };
}

export function createCartItem(overrides = {}) {
  return {
    ...createProduct(),
    quantity: 1,
    ...overrides,
  };
}

export function createReview(overrides = {}) {
  return {
    id: "review-1",
    name: "Amina",
    rating: 5,
    comment: "The flowers were beautiful and arrived on time.",
    ...overrides,
  };
}