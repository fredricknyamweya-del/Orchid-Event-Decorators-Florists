import { business } from "../data/business.js";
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