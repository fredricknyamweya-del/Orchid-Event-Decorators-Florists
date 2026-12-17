import { useEffect, useState } from "react";
import { formatCurrency } from "../../utils/currency.js";
import { buildWhatsAppUrl } from "../../utils/whatsapp.js";
import { business, createWhatsAppMessage } from "../../data/business.js";
import { productImageUrl } from "../../api.js";
import { Link } from "react-router-dom";

function ProductCard({ product, onAddToCart }) {
  const [failedImage, setFailedImage] = useState(null);
  const [wasAdded, setWasAdded] = useState(false);
  const whatsappMessage = createWhatsAppMessage(
    `I'd like to order: ${product.name} (${formatCurrency(product.price)}). Delivery area: ____ .`,
  );
  const whatsappHref = business.whatsappNumber
    ? buildWhatsAppUrl(whatsappMessage)
    : "#shop";

  useEffect(() => {
    if (!wasAdded) return undefined;

    const timeoutId = window.setTimeout(() => setWasAdded(false), 2500);
    return () => window.clearTimeout(timeoutId);
  }, [wasAdded]);

  const handleAddToCart = () => {
    onAddToCart(product);
    setWasAdded(true);
  };

  return (
    <article className="product-card">
      {failedImage !== null && failedImage === product.image ? (
        <div
          aria-label={`${product.name} image placeholder. Add ${product.image} to frontend/public.`}
          className="product-image-placeholder"
          role="img"
        >
          <span>Product image needed</span>
          <span className="product-image-path">{product.image}</span>
        </div>
      ) : (
        <Link aria-label={`View ${product.name}`} to={`/flowers/${encodeURIComponent(product.id)}`}>
          <img
            alt={`${product.name} floral arrangement`}
            className="product-image"
            loading="lazy"
            decoding="async"
            width="840"
            height="1000"
            onError={() => setFailedImage(product.image)}
            src={productImageUrl(product.image)}
          />
        </Link>
      )}
      <div className="product-card-content">
        <div className="product-card-title-row">
          <h3>
            <Link to={`/flowers/${encodeURIComponent(product.id)}`}>{product.name}</Link>
          </h3>
          <span className="product-price">{formatCurrency(product.price)}</span>
        </div>
        <p className="product-description">{product.description}</p>
        {product.includes && (
          <div className="product-includes">
            <p className="eyebrow">Includes</p>
            <ul>
              {product.includes.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        )}
        <p className="delivery-tag">Same-day delivery</p>
        <div className="product-actions">
          <button
            className="button button-dark w-full"
            onClick={handleAddToCart}
            type="button"
          >
            Add to Cart
          </button>
          <a
            aria-label={
              business.whatsappNumber
                ? `Order ${product.name} via WhatsApp in a new tab`
                : "Set VITE_WHATSAPP_NUMBER to enable WhatsApp ordering"
            }
            className="button button-whatsapp w-full"
            href={whatsappHref}
            rel={business.whatsappNumber ? "noopener noreferrer" : undefined}
            target={business.whatsappNumber ? "_blank" : undefined}
          >
            Order via WhatsApp
          </a>
        </div>
        <p aria-live="polite" className="product-added-message">
          {wasAdded ? `${product.name} added to cart.` : ""}
        </p>
      </div>
    </article>
  );
}

export default ProductCard;