import { HOME_DESCRIPTION, HOME_TITLE } from "../seo/copy.js";
import { SITE_NAME } from "../data/business.js";

const DEFAULT_IMAGE = "/og-default.jpg";
const configuredSiteUrl = import.meta.env.VITE_SITE_URL?.trim().replace(/\/+$/, "");

if (import.meta.env.PROD && !configuredSiteUrl) {
  console.error(
    "SEO CONFIGURATION ERROR: VITE_SITE_URL is required in production. Set it to the public HTTPS origin.",
  );
}

export function getSiteUrl() {
  if (configuredSiteUrl) return configuredSiteUrl;
  if (import.meta.env.PROD && typeof window !== "undefined") {
    return window.location.origin;
  }
  return "http://localhost:5173";
}

function absoluteUrl(value) {
  return new URL(value, `${getSiteUrl()}/`).href;
}

export default function Seo({
  title = HOME_TITLE,
  description = HOME_DESCRIPTION,
  path = "/",
  image = DEFAULT_IMAGE,
  noindex = false,
  jsonLd,
  type = "website",
  imageWidth,
  imageHeight,
}) {
  const canonical = absoluteUrl(path);
  const imageUrl = absoluteUrl(image);
  const fallbackIsOgImage = image === DEFAULT_IMAGE;
  const ogWidth = imageWidth || (fallbackIsOgImage ? 1200 : undefined);
  const ogHeight = imageHeight || (fallbackIsOgImage ? 630 : undefined);

  return (
    <>
      <title>{title}</title>
      <meta name="description" content={description} />
      <link rel="canonical" href={canonical} />
      {noindex && <meta name="robots" content="noindex,nofollow" />}
      <meta property="og:type" content={type} />
      <meta property="og:title" content={title} />
      <meta property="og:description" content={description} />
      <meta property="og:url" content={canonical} />
      <meta property="og:image" content={imageUrl} />
      {ogWidth && <meta property="og:image:width" content={String(ogWidth)} />}
      {ogHeight && <meta property="og:image:height" content={String(ogHeight)} />}
      <meta property="og:site_name" content={SITE_NAME} />
      <meta property="og:locale" content="en_KE" />
      <meta name="twitter:card" content="summary_large_image" />
      <meta name="twitter:title" content={title} />
      <meta name="twitter:description" content={description} />
      <meta name="twitter:image" content={imageUrl} />
      {jsonLd && (
        <script type="application/ld+json">{JSON.stringify(jsonLd)}</script>
      )}
    </>
  );
}