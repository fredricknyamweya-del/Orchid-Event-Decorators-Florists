# Orchid SEO

## What Was Built

The storefront uses React 19 native document metadata through `frontend/src/components/Seo.jsx`.
The Flask backend injects server-rendered head tags into `frontend/dist/index.html` for `/`,
`/flowers/<slug>`, and `/services/<slug>`, and it supplies noindex shells for admin and unknown
SEO routes.

The implementation includes:

- Static title, description, canonical, Open Graph, Twitter, theme, manifest, favicon and
  noscript foundations in `frontend/index.html`.
- React metadata for the storefront, admin routes, and not-found page.
- Florist and Product JSON-LD helpers in `frontend/src/seo/jsonld.js`.
- Crawlable product and service routes.
- Dynamic `GET /robots.txt` and `GET /sitemap.xml` in Flask.
- Escaped HTML metadata and JSON-LD database values.
- ETag and `Last-Modified` handling for injected SEO pages.
- No aggregate ratings or review structured data.

## Titles and Descriptions

Home title:

`Florist & Event Decor in Nairobi | Orchid Event Planners`

Home description:

`Same-day flower delivery, bouquets, gift packages and event decor in Nairobi. Weddings, birthdays, AGMs and more. Order on WhatsApp.`

Product title:

`{name} | Flowers in Nairobi | Orchid Event Planners`

The product name is shortened when necessary to keep the title at or below 60 characters.
The product description uses the first 150 characters. Product JSON-LD description uses the
complete database description.

Service title:

`{service title} in Nairobi | Orchid Event Planners`

The name is shortened when necessary to keep the title at or below 60 characters. Because the
project has no individual service descriptions, service metadata uses the existing business
profile description, shortened to 150 characters.

The following copy remains `[EDIT]` until approved:

- Home title and description.
- Not-found title and description.
- Product title pattern.
- Service title pattern.
- Admin title and description wording.
- Confirmation of the final business name.
- Confirmation of product-description copy in search snippets.
- Confirmation of the business profile description for service snippets.

## Environment Variables

Frontend:

- `VITE_SITE_URL`: public HTTPS origin without a trailing slash.
- Development fallback: `http://localhost:5173`.
- Production builds must set `VITE_SITE_URL`; a missing value is reported loudly.

Backend:

- `SITE_URL`: public HTTPS origin without a trailing slash.
- Development fallback: `http://localhost:5173`.
- In production, set `ENVIRONMENT=production` or `APP_ENV=production` together with `SITE_URL`.
- Missing production `SITE_URL` produces a server-start warning.

The frontend business facts come from `frontend/src/data/business.js`. The matching backend
SEO constants come from `backend/app/core/constants.py`; they must stay synchronized.

## Adding a Page Type

1. Add the React route in `frontend/src/App.jsx`.
2. Add or reuse a page component and a `Seo` call.
3. Add the title and description generation in `frontend/src/seo/copy.js`.
4. Add JSON-LD only for facts confirmed by project data. Never add ratings or reviews.
5. Add the Flask route and any database lookup in `backend/app/main.py`.
6. Return a 404 SPA shell with `noindex,nofollow` for unknown records.
7. Add sitemap entries and, if the route is public, robots metadata.
8. Add frontend and backend tests for canonical URL, title, noindex behavior and escaping.

## Verification

Run frontend checks:

```bash
cd frontend
npm run test
npm run lint
npm run build
```

Run backend checks:

```bash
cd backend
python3 -m pytest
```

Inspect curl headers and HTML in development or staging:

```bash
curl -s http://localhost:8000/
curl -s http://localhost:8000/flowers/<product-slug>
curl -s http://localhost:8000/services/tents-and-decor
curl -s http://localhost:8000/robots.txt
curl -s http://localhost:8000/sitemap.xml
curl -I http://localhost:8000/admin/products
curl -I http://localhost:8000/unknown-page
```

Confirm the response contains one title, one canonical, the correct description and Open Graph
values, and no duplicate static SEO tags.

## Launch Checklist

- Set `SITE_URL` and `VITE_SITE_URL` to the same public HTTPS origin.
- Supply `frontend/public/og-default.jpg` at 1200 x 630 pixels.
- Supply `frontend/public/favicon-32x32.png` at 32 x 32 pixels.
- Supply `frontend/public/apple-touch-icon.png` at 180 x 180 pixels.
- Supply `frontend/public/icons/icon-192.png` at 192 x 192 pixels.
- Supply `frontend/public/icons/icon-512.png` at 512 x 512 pixels.
- Confirm the final business name: currently `Orchid Event Planners`.
- Approve every copy line marked `[EDIT]`.
- Confirm the Google Business/Profile name, address and phone before launch.
- Confirm the Facebook business URL before adding `sameAs`; the project currently has only a generic Facebook homepage URL.
- Confirm geo coordinates before adding schema geo fields.
- Submit `/sitemap.xml` in Google Search Console.
- Claim or update the Google Business Profile with matching name, address and phone.
- Run Google's Rich Results Test on the home and a product page.
- Run PageSpeed Insights on the public storefront.
- Check mobile usability, viewport behavior and the `en-KE` language setting.
- Re-run tests and build after supplying assets or changing SEO copy.

## Link Preview Testing

Send a public storefront or product URL in WhatsApp and inspect the generated card. Use the
Facebook Sharing Debugger for an indexed fetch and rescrape after metadata or image changes.
