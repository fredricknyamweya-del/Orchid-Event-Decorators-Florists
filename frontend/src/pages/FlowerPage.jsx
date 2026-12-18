import { Link, useParams } from "react-router-dom";
import { createWhatsAppMessage } from "../data/business.js";
import { productImageUrl } from "../api.js";
import { useProducts, fallbackProducts } from "../context/ProductsContext.jsx";
import Seo, { getSiteUrl } from "../components/Seo.jsx";
import { productTitle } from "../seo/copy.js";
import { productJsonLd } from "../seo/jsonld.js";
import NotFound from "./NotFound.jsx";
import { buildWhatsAppUrl } from "../utils/whatsapp.js";
import { formatCurrency } from "../utils/currency.js";

export default function FlowerPage() {
  const { slug } = useParams();
  const { products, isLoading, catalogError } = useProducts();
  const product = products.find((item) => item.id === slug) ||
    ((isLoading || catalogError) &&
      fallbackProducts.find((item) => item.id === slug));

  if (!product) {
    return isLoading ? (
      <main className="mx-auto min-h-screen max-w-3xl px-6 py-24">
        <p role="status">Loading product…</p>
      </main>
    ) : (
      <NotFound />
    );
  }

  const canonicalPath = `/flowers/${encodeURIComponent(product.id)}`;
  const image = productImageUrl(product.image);
  const socialImage =
    image && image.startsWith("/uploads/")
      ? image
      : image && image.startsWith("/images/") && !/^\/images\/(bouquets|packages)\//.test(image)
        ? image
        : "/og-default.jpg";
  const absoluteImage = new URL(socialImage, `${getSiteUrl()}/`).href;
  const absolutePageUrl = new URL(canonicalPath, `${getSiteUrl()}/`).href;
  const orderMessage = createWhatsAppMessage(
    `I'd like to order: ${product.name} (${formatCurrency(product.price)}). Delivery area: ____ .`,
  );
  const relatedProducts = products
    .filter((item) => item.id !== product.id)
    .slice(0, 3);

  // [EDIT: confirm use of the product description in search snippets.]
  return (
    <main className="mx-auto min-h-screen max-w-6xl px-5 py-10 sm:px-8 sm:py-16">
      <Seo
        title={productTitle(product.name)}
        description={product.description.slice(0, 150)}
        path={canonicalPath}
        image={socialImage}
        type="product"
        imageWidth={socialImage === "/og-default.jpg" ? 1200 : undefined}
        imageHeight={socialImage === "/og-default.jpg" ? 630 : undefined}
        jsonLd={productJsonLd(
          product,
          absolutePageUrl,
          absoluteImage,
        )}
      />
      <Link className="text-sm underline underline-offset-4" to="/#shop">
        Back to shop
      </Link>
      <article className="mt-8 grid gap-8 md:grid-cols-2 md:items-start">
        <img
          alt={`${product.name} floral arrangement`}
          className="aspect-[0.84] w-full object-cover"
          decoding="async"
          height="1000"
          loading="eager"
          src={image}
          width="840"
        />
        <div>
          <h1 className="font-display text-5xl font-light">{product.name}</h1>
          <p className="mt-4 text-xl">{formatCurrency(product.price)}</p>
          <p className="mt-6 leading-7">{product.description}</p>
          {product.includes?.length > 0 && (
            <section aria-labelledby="package-contents" className="mt-8">
              <h2 className="text-lg font-semibold" id="package-contents">
                Package contents
              </h2>
              <ul className="mt-3 list-disc space-y-1 pl-5">
                {product.includes.map((item) => <li key={item}>{item}</li>)}
              </ul>
            </section>
          )}
          <a
            className="button button-whatsapp mt-8 inline-flex"
            href={buildWhatsAppUrl(orderMessage)}
            rel="noopener noreferrer"
            target="_blank"
          >
            Order via WhatsApp
          </a>
        </div>
      </article>
      {relatedProducts.length > 0 && (
        <section aria-labelledby="related-products" className="mt-16">
          <h2 className="font-display text-3xl" id="related-products">
            More flowers and gifts
          </h2>
          <div className="mt-6 grid gap-5 sm:grid-cols-2 md:grid-cols-3">
            {relatedProducts.map((item) => (
              <Link
                className="block"
                key={item.id}
                to={`/flowers/${encodeURIComponent(item.id)}`}
              >
                <img
                  alt={`${item.name} floral arrangement`}
                  className="aspect-[0.84] w-full object-cover"
                  decoding="async"
                  height="1000"
                  loading="lazy"
                  src={productImageUrl(item.image)}
                  width="840"
                />
                <h3 className="mt-3 font-semibold">{item.name}</h3>
                <p className="mt-1">{formatCurrency(item.price)}</p>
              </Link>
            ))}
          </div>
        </section>
      )}
    </main>
  );
}