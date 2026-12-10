import { useState } from "react";
import { useCart } from "../../context/CartContext.jsx";
import ProductCard from "../shop/ProductCard.jsx";
import ProductTabs from "../shop/ProductTabs.jsx";
import { useProducts } from "../../context/ProductsContext.jsx";

function Shop() {
  const [activeTab, setActiveTab] = useState("bouquets");
  const { addItem, openCart } = useCart();
  const { products: catalog, catalogError } = useProducts();
  const products = catalog.filter((product) =>
    activeTab === "bouquets"
      ? product.category === "bouquet"
      : product.category === "package",
  );

  const handleAddToCart = (product) => {
    addItem(product);
    openCart();
  };

  return (
    <section aria-labelledby="shop-heading" className="shop-section" id="shop">
      <div className="mx-auto max-w-[90rem] px-5 py-16 sm:px-8 sm:py-24 lg:px-12">
        <div className="shop-heading-row">
          <div>
            <p className="eyebrow text-rose">Made with care · Priced in KSh</p>
            <h2
              className="mt-4 font-display text-5xl font-light leading-none sm:text-6xl"
              id="shop-heading"
            >
              Find your flowers
            </h2>
            <p className="mt-4 max-w-xl text-sm leading-7 text-wine-muted">
              Thoughtful bouquets and ready-to-gift packages for every kind of
              occasion.
            </p>
          </div>
          <ProductTabs activeTab={activeTab} onChange={setActiveTab} />
        </div>
        <div
          aria-labelledby={`products-tab-${activeTab}`}
          className="product-grid"
          id="products-panel"
          role="tabpanel"
          tabIndex={0}
        >
          {catalogError && (
            <p className="col-span-full text-center text-sm text-wine-muted" role="status">
              The live catalogue is unavailable. Showing the saved sample
              products instead.
            </p>
          )}
          {products.map((product) => (
            <ProductCard
              key={product.id}
              onAddToCart={handleAddToCart}
              product={product}
            />
          ))}
          {products.length === 0 && (
            <p className="col-span-full py-10 text-center text-sm text-wine-muted">
              New arrangements are on their way. Please check back soon.
            </p>
          )}
        </div>
      </div>
    </section>
  );
}

export default Shop;