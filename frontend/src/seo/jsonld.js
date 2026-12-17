import { business, SITE_NAME } from "../data/business.js";
import { getSiteUrl } from "../components/Seo.jsx";

export function businessJsonLd() {
  const telephone = business.phones[0]?.international.replace(/[^\d+]/g, "");
  const address = {
    "@type": "PostalAddress",
    streetAddress: business.location,
    addressLocality: "Nairobi",
    addressCountry: "KE",
  };

  return {
    "@context": "https://schema.org",
    "@type": "Florist",
    name: business.name,
    url: `${getSiteUrl()}/`,
    ...(telephone && { telephone }),
    ...(business.email && { email: business.email }),
    address,
  };
}

export function productJsonLd(product, url, imageUrl) {
  const price = Number(product.price);
  return {
    "@context": "https://schema.org",
    "@type": "Product",
    name: product.name,
    ...(product.description && { description: product.description }),
    ...(imageUrl && { image: imageUrl }),
    sku: product.id,
    brand: { "@type": "Brand", name: SITE_NAME },
    offers: {
      "@type": "Offer",
      price,
      priceCurrency: "KES",
      availability: "https://schema.org/InStock",
      url,
    },
  };
}