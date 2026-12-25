# FRONTEND_AUDIT

> Historical audit snapshot. Its auth/storage findings predate the cookie-auth implementation and are not current. Use `docs/API.md` and `docs/CONNECTING.md` for the active `HttpOnly` session-cookie and CSRF contract.

## 1. STACK AND SCRIPTS

| Item | Exact value |
|---|---|
| react | `^19.0.0` |
| react-dom | `^19.0.0` |
| react-router-dom | `^7.0.0` |
| vite | `^7.0.0` |
| tailwindcss | `^4.0.0` |
| @vitejs/plugin-react | `^5.0.0` |
| @tailwindcss/postcss | `^4.0.0` |
| @eslint/js | `^9.0.0` |
| @testing-library/jest-dom | `^6.0.0` |
| @testing-library/react | `^16.0.0` |
| @testing-library/user-event | `^14.0.0` |
| eslint | `^9.0.0` |
| eslint-plugin-react-hooks | `^5.0.0` |
| eslint-plugin-react-refresh | `^0.4.0` |
| globals | `^15.0.0` |
| jsdom | `^26.0.0` |
| postcss | `^8.4.0` |
| vitest | `^5.1.2` |
| Node engines | `>=20` |

All dependency versions are declared in `frontend/package.json:2-38`.

Scripts exactly:

```text
dev = vite
build = vite build
preview = vite preview
lint = eslint .
test = vitest run
test:watch = vitest
```

References: `frontend/package.json:11-38`.

Environment variables:

| Variable | Default | Reference |
|---|---|---|
| `VITE_API_URL` | `http://localhost:8000` | `frontend/src/api.js:1-3` |
| `VITE_DEMO_AUTH` | No explicit value; demo auth is enabled because code checks `!== "false"`, so the default effective value is enabled | `frontend/src/api.js:6` |
| `VITE_WHATSAPP_NUMBER` | `254726794785` | `frontend/src/data/business.js:1,28` |

Vite config: `frontend/vite.config.js:1-6`: plugins = `[react()]`; dev proxy = NOT FOUND; base path = NOT FOUND (Vite default); alias = NOT FOUND.

## 2. ROUTES

| Route | Component/handling | Protected | Unauthenticated behavior |
|---|---|---|---|
| `/admin/*` | `AdminArea`: if no token, `AdminLogin`; if token, `AdminLayout` wrapping `ProductsPage` | YES | Renders `AdminLogin` | `frontend/src/App.jsx:55-76` |
| `*` | `Storefront` | NO | N/A | `frontend/src/App.jsx:31-76` |

`/admin/login` is not a separately declared React route. The `/admin/*` route renders `AdminLogin` when the session token is absent; `AdminLogin` navigates to `/admin` after sign-in. `frontend/src/App.jsx:55-76`, `frontend/src/pages/admin/AdminLogin.jsx:13-20`.

Storefront section anchors are:

| Anchor | Section | Reference |
|---|---|---|
| `#home` | Hero | `frontend/src/components/sections/Hero.jsx:20-23` |
| `#shop` | Shop | `frontend/src/components/sections/Shop.jsx:22` |
| `#portfolio` | Portfolio | `frontend/src/components/sections/Portfolio.jsx:34-38` |
| `#story` | Our Story | `frontend/src/components/sections/OurStory.jsx:8` |
| `#inquiry` | Inquiry | `frontend/src/components/sections/InquirySection.jsx:6-10` |
| `#contact` | Contact | `frontend/src/components/sections/Contact.jsx:10` |
| `#reviews` | Reviews | `frontend/src/components/sections/Reviews.jsx:18-23` |

Tracked nav anchors: `home`, `shop`, `portfolio`, `story`, `inquiry`, `contact`, `reviews`. Reference: `frontend/src/App.jsx:22-30`.

Exact header labels:

- Desktop nav: `Home`, `Our Story`, `Contact`, `Inquiry`, `Shop Now`, `Sign In`. `frontend/src/components/layout/Header.jsx:9-14,103-145`
- Mobile nav: `Home`, `Our Story`, `Contact`, `Inquiry`, `Shop Now`, `WhatsApp`, `Sign In`. `frontend/src/components/layout/Header.jsx:132-145`, `frontend/src/components/layout/MobileMenu.jsx:28-55`
- Footer: NO nav labels; only copyright text `© {year} Orchid Event Planners. All rights reserved.` `frontend/src/components/layout/Footer.jsx:3-10`
- Other mounted mobile header links: cart icon has no text label; mobile sticky bar does not appear in `App.jsx` and is NOT FOUND in the render tree. `frontend/src/components/layout/StickyMobileBar.jsx:12-35`

## 3. API CALLS

Every call is through `fetch` in `frontend/src/api.js:20`. The base is `VITE_API_URL || "http://localhost:8000"` with trailing `/` removed. `frontend/src/api.js:1-3`.

| File | Method | Full URL/path | Headers | Credentials | Request body | Response fields used |
|---|---|---|---|---|---|---|
| `src/api.js` | `POST` | `${API_BASE_URL}/api/auth/login` | `Authorization` added only for existing non-demo token; otherwise no auth header. `Content-Type: application/json` | NOT FOUND; `credentials` is not set | `{ "email": email, "password": password }` | `access_token` read by login caller | `frontend/src/api.js:20-20,62-74`, `frontend/src/pages/admin/AdminLogin.jsx:13-18` |
| `src/api.js` | `GET` | `${API_BASE_URL}/api/auth/me` | Bearer token if real session token; `Authorization` header omitted for demo token | NOT FOUND | NONE | `email` read by `AdminLayout` | `frontend/src/api.js:10-16,77-91`, `frontend/src/pages/admin/AdminLayout.jsx:8-15` |
| `src/api.js` | `GET` | `${API_BASE_URL}/api/products` | Bearer token if real session token | NOT FOUND | NONE | Array of products; each `id`, `name`, `price`, `image`, `description`, `category`, `includes` used by storefront/admin | `frontend/src/api.js:92-99`, `frontend/src/context/ProductsContext.jsx:23-37` |
| `src/api.js` | `POST` | `${API_BASE_URL}/api/products` | Bearer token; `Content-Type: application/json` | NOT FOUND | Full product object: `id`, `name`, `category`, `price`, `image`, `description`, `includes` | Response body is not read as fields | `frontend/src/api.js:100-102`, `frontend/src/pages/admin/ProductsPage.jsx:80-93` |
| `src/api.js` | `PUT` | `${API_BASE_URL}/api/products/{id}` | Bearer token; `Content-Type: application/json` | NOT FOUND | Full product object: `id`, `name`, `category`, `price`, `image`, `description`, `includes` | Response body is not read as fields | `frontend/src/api.js:103-106`, `frontend/src/pages/admin/ProductsPage.jsx:80-93` |
| `src/api.js` | `DELETE` | `${API_BASE_URL}/api/products/{id}` | Bearer token | NOT FOUND | NONE | 204 returns `null`; other success body not read | `frontend/src/api.js:107-108`, `frontend/src/pages/admin/ProductsPage.jsx:97-107` |
| `src/api.js` | `POST` | `${API_BASE_URL}/api/products/images` | Bearer token; for `FormData` wrapper does not set `Content-Type` | NOT FOUND | `FormData` field `image` containing the selected file | `image` read from result and placed in `editingProduct.image` | `frontend/src/api.js:109-112`, `frontend/src/pages/admin/ProductsPage.jsx:65-77,169` |

Demo login behavior:

- If `VITE_DEMO_AUTH` is absent or not exactly `"false"`, `api.login` does not call the backend. It rejects missing/empty normalized email/password, then returns `access_token: "orchid-demo:" + encodeURIComponent(normalizedEmail)`. `frontend/src/api.js:62-76`
- Demo auth is enabled in UI and displays a preview-only warning. `frontend/src/pages/admin/AdminLogin.jsx:43-48`

Wrapper and error logic: network failures become `Could not connect to the server at ${API_BASE_URL}. Check that the backend is running and try again.`; abort is rethrown; unreadable JSON, invalid successful JSON, HTTP body `detail`, status fallback, and 401 session removal/`/admin/login` redirect are implemented. `frontend/src/api.js:20-57`

No `axios`, WebSocket, EventSource, or XMLHttpRequest call found. `frontend/src/api.js:20`, workspace-wide source grep.

## 4. DATA FILES AND SHAPES

### `frontend/src/data/products.js`

Count: 6 bouquet items and 3 package items = 9 total. Bouquet shape: `{ id: string, name: string, price: number, image: string, description: string, category: "bouquet" }`. Package shape adds `includes: string[]`. References: `frontend/src/data/products.js:1-78`.

First two bouquet items verbatim:

```json
{
  "id": "classic-red-roses",
  "name": "Classic Red Roses",
  "price": 4500,
  "image": "/images/bouquets/classic-red-roses.jpg",
  "description": "A timeless gathering of richly coloured red roses.",
  "category": "bouquet"
}
```

```json
{
  "id": "blush-peonies",
  "name": "Blush Peonies",
  "price": 6500,
  "image": "/images/bouquets/blush-peonies.jpg",
  "description": "Soft blush peonies arranged with an airy, romantic feel.",
  "category": "bouquet"
}
```

References: `frontend/src/data/products.js:3-16`.

First two package items verbatim:

```json
{
  "id": "thoughtful-moment",
  "name": "Thoughtful Moment",
  "price": 6500,
  "image": "/images/packages/thoughtful-moment.jpg",
  "description": "A considered little collection for a meaningful day.",
  "category": "package",
  "includes": ["Seasonal bouquet", "Handwritten message card"]
}
```

```json
{
  "id": "celebration-box",
  "name": "Celebration Box",
  "price": 9500,
  "image": "/images/packages/celebration-box.jpg",
  "description": "A joyful gift set made for a special celebration.",
  "category": "package",
  "includes": ["Signature bouquet", "Gift box", "Handwritten message card"]
}
```

References: `frontend/src/data/products.js:53-69`.

### `frontend/src/data/portfolio.js`

Count: 6. Item shape: `{ id: string, title: string, image: string, description: string }`. `frontend/src/data/portfolio.js:1-38`.

First two items verbatim:

```json
{
  "id": "wedding-arch",
  "title": "Wedding arch",
  "image": "/images/portfolio/wedding-arch.jpg",
  "description": "Garden wedding ceremony framed with seasonal blooms."
}
```

```json
{
  "id": "gala-centrepieces",
  "title": "Gala centrepieces",
  "image": "/images/portfolio/gala-centrepieces.jpg",
  "description": "Rose and candle centrepieces for an elegant evening gala."
}
```

References: `frontend/src/data/portfolio.js:2-12`.

### `frontend/src/data/reviews.js`

Count: 6. Item shape: `{ id: string, name: string, occasion: string, location: string, rating: number, text: string }`. `frontend/src/data/reviews.js:1-50`.

First two items verbatim:

```json
{
  "id": "wanjiku-wedding",
  "name": "Wanjiku M.",
  "occasion": "Wedding",
  "location": "Karen",
  "rating": 5,
  "text": "The arch looked beautiful in the late afternoon light, and every table flower felt consistent with the colours we chose. They handled the last-minute venue update calmly too."
}
```

```json
{
  "id": "amina-birthday",
  "name": "Amina K.",
  "occasion": "Birthday bouquet",
  "location": "Lavington",
  "rating": 5,
  "text": "I sent a rushed request in the morning and the bouquet was delivered that afternoon. My sister called when it arrived—she loved the soft peach roses and greenery."
}
```

References: `frontend/src/data/reviews.js:2-16`.

### `frontend/src/data/business.js`

No array item count applies. Exact top-level fields: `name: string`, `tagline: string`, `owner: string`, `description: string`, `closingLine: string`, `brand: { colors: string, logo: string }`, `phones: Array<{ local: string, international: string, href: string }>`, `whatsappNumber: string getter`, `email: string`, `postalAddress: string`, `location: string`, `mapListingName: string`, `facebook: { name: string, url: string }`, `services: string[]`, `clients: string[]`, `hours: string`. `frontend/src/data/business.js:3-67`.

Image paths and file existence:

| Referenced path | Exists under `frontend/public` | Reference |
|---|---|---|
| `/images/hero/hero-flowers.jpg` | YES | `frontend/src/components/sections/Hero.jsx:26`; `frontend/public/images/hero/hero-flowers.jpg` |
| `/images/story/orchid-florist-story.jpg` | NO | `frontend/src/components/sections/OurStory.jsx:5` |
| `/images/bouquets/classic-red-roses.jpg` | NO | `frontend/src/data/products.js:6` |
| `/images/bouquets/blush-peonies.jpg` | NO | `frontend/src/data/products.js:14` |
| `/images/bouquets/spring-tulips.jpg` | NO | `frontend/src/data/products.js:22` |
| `/images/bouquets/white-lilies.jpg` | NO | `frontend/src/data/products.js:30` |
| `/images/bouquets/sunshine-sunflowers.jpg` | NO | `frontend/src/data/products.js:38` |
| `/images/bouquets/purple-orchids.jpg` | NO | `frontend/src/data/products.js:46` |
| `/images/packages/thoughtful-moment.jpg` | NO | `frontend/src/data/products.js:57` |
| `/images/packages/celebration-box.jpg` | NO | `frontend/src/data/products.js:66` |
| `/images/packages/orchid-keepsake.jpg` | NO | `frontend/src/data/products.js:75` |
| `/images/portfolio/wedding-arch.jpg` | NO | `frontend/src/data/portfolio.js:5` |
| `/images/portfolio/gala-centrepieces.jpg` | NO | `frontend/src/data/portfolio.js:11` |
| `/images/portfolio/church-altar.jpg` | NO | `frontend/src/data/portfolio.js:17` |
| `/images/portfolio/baby-shower.jpg` | NO | `frontend/src/data/portfolio.js:23` |
| `/images/portfolio/anniversary-dinner.jpg` | NO | `frontend/src/data/portfolio.js:29` |
| `/images/portfolio/corporate-launch.jpg` | NO | `frontend/src/data/portfolio.js:35` |

Product categories/kinds: categories are exactly `"bouquet"` and `"package"`. Bouquets/packages are distinguished by `category`; bouquets export is combined from `bouquets`, packages from `giftPackages`, and both are filtered in the shop by category. `frontend/src/data/products.js:1-78`, `frontend/src/context/ProductsContext.jsx:11-15`, `frontend/src/components/sections/Shop.jsx:10-15`.

Package contents come from the `includes: string[]` field. In the admin editor, package contents are a newline-separated textarea split with `.split("\n")`, trimmed and empty lines removed. `frontend/src/data/products.js:60,69,78`, `frontend/src/pages/admin/ProductsPage.jsx:177`.

## 5. FORMS AND VALIDATION

### Inquiry form

Component: `frontend/src/components/forms/InquiryForm.jsx:1-284`.

| Field | Input type | Label | Required | Limits/options | Validation |
|---|---|---|---|---|---|
| `name` | `text` | `Your name` | YES | NONE | Trimmed length must be at least 2; error `Please enter your name.` | `frontend/src/components/forms/InquiryForm.jsx:32,65-67,190-205` |
| `phone` | `tel` | `Phone / WhatsApp` | YES | NONE | Digits length 7-15; error `Enter a valid phone number, including the country code if possible.` | `frontend/src/components/forms/InquiryForm.jsx:34-39,70-74` |
| `email` | `email` | `Email (optional)` | NO | NONE | If present, exact regex `/^[^\s@]+@[^\s@]+\.[^\s@]+$/`; trimmed; error `Enter a valid email address or leave this field empty.` | `frontend/src/components/forms/InquiryForm.jsx:44-45,76-81` |
| `occasion` | `select` | `Occasion` | YES | `Select an occasion`; `Wedding`; `Birthday`; `Anniversary`; `Corporate event`; `Church event`; `Baby shower`; `Other` | Empty error `Choose an occasion.` | `frontend/src/components/forms/InquiryForm.jsx:212-236` |
| `dateNeeded` | `date` | `Date needed` | YES | `min` is current `Africa/Nairobi` date | Empty error `Choose the date you need the flowers.`; before today error `Choose today or a future date.` | `frontend/src/components/forms/InquiryForm.jsx:15-29,47,82-89,200` |
| `budget` | `select` | `Budget range` | NO | `Select a range`; `Under KSh 10,000`; `KSh 10,000–30,000`; `KSh 30,000–60,000`; `Over KSh 60,000` | NONE | `frontend/src/components/forms/InquiryForm.jsx:239-254` |
| `venue` | `text` | `Venue or area` | YES | Placeholder `e.g. Karen, Nairobi`; NO maxLength | Trimmed non-empty; error `Add the venue or delivery area.` | `frontend/src/components/forms/InquiryForm.jsx:51-54,90,194-205` |
| `colours` | `text` | `Colours or flowers` | NO | Placeholder `Your preferred palette or blooms`; NO maxLength | NONE | `frontend/src/components/forms/InquiryForm.jsx:55-60,194-205` |
| `details` | `textarea` | `Tell us a little more` | YES | `maxLength=1500`; rows 5; placeholder `Share the details that will help us understand your plans.` | Trimmed length at least 10; error `Please share a few details (at least 10 characters).` | `frontend/src/components/forms/InquiryForm.jsx:91-93,256-274` |

Phone exact normalization: `form.phone.replace(/\D/g, "")`; accepted length 7-15 only. It is sent as `form.phone.trim()` in the WhatsApp message, not converted to digits. `frontend/src/components/forms/InquiryForm.jsx:71-74,101-109`

Nairobi today: `Intl.DateTimeFormat("en-CA", { day: "2-digit", month: "2-digit", timeZone: "Africa/Nairobi", year: "numeric" })` and rendered `${year}-${month}-${day}`. `frontend/src/components/forms/InquiryForm.jsx:15-29`.

Submit: builds and opens a WhatsApp URL only; no API call. TODO in code: `// TODO: Replace the WhatsApp handoff with a backend inquiry API when one is available.` `frontend/src/components/forms/InquiryForm.jsx:136-144`

### Review form

Component: `frontend/src/components/forms/ReviewForm.jsx:1-130`.

| Field | Input type | Label | Required | Limits | Validation |
|---|---|---|---|---|---|
| `name` | Default `text` | `Your name` | NOT explicitly marked as required | NO maxLength | Trimmed length at least 2; error `Please enter your name.` | `frontend/src/components/forms/ReviewForm.jsx:5,18-22,73-82` |
| `rating` | Interactive star component | `Your rating` | NOT explicit HTML required | 1-5 by component interaction | Less than 1 error `Choose a star rating.` | `frontend/src/components/forms/ReviewForm.jsx:19-22,85-101` |
| `review` | `textarea` | `Your review` | NOT explicit HTML required | `maxLength=1000`; rows 5 | Trimmed length at least 10; error `Please write at least 10 characters.` | `frontend/src/components/forms/ReviewForm.jsx:7,20-23,106-116` |

Submit: builds WhatsApp message and renders an `Open WhatsApp` link; no API call. `frontend/src/components/forms/ReviewForm.jsx:25-43,49-63`.

### Admin login form

Component: `frontend/src/pages/admin/AdminLogin.jsx:1-70`.

| Field | Input type | Label | Required | Validation |
|---|---|---|---|---|
| `email` | `email` | `Email address` | YES | Native browser `required` and `type="email"`; placeholder `admin@example.com`. Demo mode additionally requires normalized email non-empty. | `frontend/src/pages/admin/AdminLogin.jsx:52-55`, `frontend/src/api.js:64-76` |
| `password` | `password` | `Password` | YES | Native browser `required`; demo mode additionally requires non-empty password. No strength check. | `frontend/src/pages/admin/AdminLogin.jsx:56-59`, `frontend/src/api.js:64-76` |

Password rules: NOT FOUND beyond required/non-empty. Error text in demo missing credentials: `Enter your email address and password to sign in.` `frontend/src/api.js:65-68`.

### Admin product form

Component: `frontend/src/pages/admin/ProductsPage.jsx:163-178`.

| Field | Input type | Label | Required | Limits/options/validation |
|---|---|---|---|---|
| `image` | `file` | `Product photograph` | Save disabled until `editingProduct.image` exists | `accept="image/jpeg,image/png,image/webp,image/gif"`; UI states `JPEG, PNG, WebP or GIF · max 5 MB`; code does not implement file-size validation | `frontend/src/pages/admin/ProductsPage.jsx:165-169,177-178` |
| `name` | `text` | `Product name` | YES | `maxLength="120"`; placeholder `e.g. Garden Rose Bouquet`; ID is slugified if empty | `frontend/src/pages/admin/ProductsPage.jsx:16-21,171` |
| `category` | `select` | `Category` | NOT explicit HTML required | `Bouquet` (`bouquet`); `Gift package` (`package`) | `frontend/src/pages/admin/ProductsPage.jsx:173` |
| `price` | `number` | `Price (KSh)` | YES | `min="0"`; placeholder `4500`; value converted with `Number(...)` | `frontend/src/pages/admin/ProductsPage.jsx:174,82-84` |
| `description` | `textarea` | `Description` | YES | `maxLength="500"`; rows 3; placeholder `Describe the flowers and the feeling they bring...` | `frontend/src/pages/admin/ProductsPage.jsx:176` |
| `includes` | `textarea` | `What's included` | NO | Shown only for category `package`; newline-separated values; split/trim/filter applied | `frontend/src/pages/admin/ProductsPage.jsx:177` |

On submit: create or update API call, refresh products, close editor. Delete uses confirmation `Remove "{name}" from the catalogue?`. `frontend/src/pages/admin/ProductsPage.jsx:80-107`.

### Delivery/card fields

`Delivery area` is a `select`, not marked required; options in Section 6. `Card message` is an optional textarea with `maxLength=300`. `frontend/src/components/shop/DeliverySelect.jsx:12-25`, `frontend/src/components/shop/CartDrawer.jsx:132-143`.

## 6. WHATSAPP AND ORDER FLOW

Builder: `phoneNumber = business.whatsappNumber?.replace(/\D/g, "")`; if missing throws `WhatsApp number is missing. Set VITE_WHATSAPP_NUMBER in frontend/.env before opening WhatsApp.`; if message is not a non-empty string throws `A non-empty WhatsApp message is required.`; URL is `https://wa.me/${phoneNumber}?text=${encodeURIComponent(message)}`. `frontend/src/utils/whatsapp.js:3-16`.

WhatsApp number: env value trimmed in `business.whatsappNumber`, otherwise hard-coded `254726794785`. `frontend/src/data/business.js:1,28`.

Exact message templates:

Product card:

```text
Hi Orchid Event Planners, I'd like to order: {product.name} ({formatCurrency(product.price)}). Delivery area: ____ .
```

`frontend/src/components/shop/ProductCard.jsx:8-12`, `frontend/src/data/business.js:69-71`.

Cart order:

```text
Hi Orchid Event Planners, I'd like to place an order:
• {item.name} x {item.quantity} — {formatCurrency(item.price * item.quantity)}
Subtotal: {formatCurrency(subtotal)}
Delivery area: {deliveryArea || "Not selected"}
Card message: {cardMessage.trim() || "None"}
```

`frontend/src/components/shop/CartDrawer.jsx:58-68`.

Inquiry:

```text
Hi Orchid Event Planners, I'd like to make an event inquiry.
Name: {form.name.trim()}
Phone / WhatsApp: {form.phone.trim()}
Email: {form.email.trim() || "Not provided"}
Occasion: {form.occasion}
Date needed: {form.dateNeeded}
Budget range: {form.budget || "Not specified"}
Venue or area: {form.venue.trim()}
Colours or flowers: {form.colours.trim() || "Not specified"}
Details: {form.details.trim()}
```

`frontend/src/components/forms/InquiryForm.jsx:96-110`.

Review:

```text
Hi Orchid Event Planners, I'd like to leave a review.
Name: {name.trim()}
Rating: {rating}/5
Review: {review.trim()}
```

`frontend/src/components/forms/ReviewForm.jsx:27-38`.

Contact/header/mobile/sticky/footer/template: all direct contact links use `Hi Orchid Event Planners, I'd like to get in touch.`. Contact “Chat on WhatsApp” uses `Hi Orchid Event Planners, I'd like to visit your studio. Could you confirm directions and opening hours?` `frontend/src/components/layout/Header.jsx:75-77`, `frontend/src/components/layout/MobileMenu.jsx:45-55`, `frontend/src/components/layout/StickyMobileBar.jsx:22-27`, `frontend/src/components/sections/Contact.jsx:65-70,102-111`. Footer itself has no WhatsApp link.

Cart storage:

- Key: `orchid-florist-cart`.
- Stored shape: `{ items: [...] }`.
- Valid item shape for persisted cart: `id: string or number`, `name: string`, finite and non-negative numeric `price`, integer `quantity > 0`; extra fields remain in items.
- Actions: `add`, `remove`, `setQuantity`, `clear`.
- Subtotal: `sum(Number(item.price) * item.quantity)`.
- Delivery fees: NOT calculated; shown as `Delivery fees are confirmed via WhatsApp.` and `Delivery fees are confirmed with you on WhatsApp.` `frontend/src/context/CartContext.jsx:9-20,45-68,108-111`, `frontend/src/components/shop/CartDrawer.jsx:171`, `frontend/src/components/shop/DeliverySelect.jsx:25`.

Delivery areas exact: `CBD`, `Westlands`, `Kilimani`, `Lavington`, `Kileleshwa`, `Karen`, `Runda`, `Other Nairobi area`. `frontend/src/components/shop/DeliverySelect.jsx:1-9`.

Same-day cut-off:

- Announcement: `Nairobi same-day delivery · Order before 12 noon`.
- Before 12:00 Africa/Nairobi: `Order before 12 noon Nairobi time for same-day delivery.`
- At/after 12:00 Africa/Nairobi: `Today's same-day cut-off has passed. Contact us to confirm delivery timing.`
- Cut-off uses `Intl.DateTimeFormat("en-GB", { hour: "numeric", hourCycle: "h23", timeZone: "Africa/Nairobi" })` and checks `nairobiHour < 12`. `frontend/src/components/layout/AnnouncementBar.jsx:1-7`, `frontend/src/utils/delivery.js:1-18`.

## 7. AUTH AND ADMIN

Login page: `/admin/*` when no token. `frontend/src/App.jsx:55-76`, `frontend/src/pages/admin/AdminLogin.jsx:1-70`.

Guard: token read from `window.sessionStorage.getItem("orchid-admin-token")`; absent means login, present means admin layout. `frontend/src/App.jsx:57-61`.

Session: demo or real token in `sessionStorage` only. Demo auth tokens begin `orchid-demo:` and are not sent as Bearer authorization. Real tokens are sent as `Authorization: Bearer {token}`. `frontend/src/api.js:8-16,62-91`.

Login endpoint: `/api/auth/login` in real mode. Current-admin endpoint: `/api/auth/me`. `frontend/src/api.js:62-91`.

Expiry: any 401 removes the token and, if path starts `/admin`, assigns `/admin/login`. No separate token expiry timestamp handling. `frontend/src/api.js:45-50`.

Logout: removes `orchid-admin-token`, sets App token state to null, navigates `/admin/login`. `frontend/src/pages/admin/AdminLayout.jsx:18-24`.

Admin pages/components that exist:

- `ProductsPage`: search, category filter, create, edit, delete, image upload, price/name/category/description/includes editing. `frontend/src/pages/admin/ProductsPage.jsx:24-178`
- `OrdersPage.jsx`: empty file; NOT FOUND
- `OrderDetail.jsx`: empty file; NOT FOUND
- `InquiriesPage.jsx`: empty file; NOT FOUND
- `ReviewsModeration.jsx`: empty file; NOT FOUND

## 8. CONTENT AND BUSINESS FACTS CURRENTLY IN THE UI

| Fact | Exact value | File |
|---|---|---|
| Business name | `Orchid Event Planners` | `frontend/src/data/business.js:4` |
| Tagline | `Elegance in Every Event: Your Imagination, Our Creation` | `frontend/src/data/business.js:5` |
| Owner | `Faith Mwangi, Certified Florist, Event and Wedding Planner` | `frontend/src/data/business.js:6` |
| Phone 1 local/international/href | `0726 794 785` / `+254 726 794 785` / `tel:+254726794785` | `frontend/src/data/business.js:15-20` |
| Phone 2 local/international/href | `0774 794 785` / `+254 774 794 785` / `tel:+254774794785` | `frontend/src/data/business.js:21-25` |
| WhatsApp number | Env `VITE_WHATSAPP_NUMBER`, default `254726794785` | `frontend/src/data/business.js:1,28` |
| Email | `orchidzevent@gmail.com` | `frontend/src/data/business.js:30` |
| Postal address | `P.O. Box 1793-00902` | `frontend/src/data/business.js:31` |
| Address/location | `Dagoretti Corner, off Ngong Road, Nairobi` | `frontend/src/data/business.js:32` |
| Hours | `Mon - Sat: 9:00 AM - 6:00 PM\nSunday: Closed` | `frontend/src/data/business.js:67` |
| Coordinates | `-1.2634768,36.760336` | `frontend/src/components/sections/Contact.jsx:94,127` |
| Map listing name | `OrchidzEvents` | `frontend/src/data/business.js:33` |
| Map links | `https://www.google.com/maps/dir/?api=1&destination=-1.2634768,36.760336`; `https://maps.app.goo.gl/42CTSVhnewyqn6Tr5` | `frontend/src/components/sections/Contact.jsx:94,133` |
| Embedded map | `https://www.google.com/maps?q=-1.2634768,36.760336&z=15&output=embed` | `frontend/src/components/sections/Contact.jsx:127` |
| Facebook name/value | `Facebook`; `https://www.facebook.com/` | `frontend/src/data/business.js:34-37` |

Services exact: `Tents and Decor`; `Event Management`; `Floral Decor`; `End of Year Party Decor and Organization`; `Wedding Planning and Decor`; `Graduation Decor`; `AGM Decor and Planning`; `Birthday Parties`; `Office Parties`; `All Kinds of Decor Lighting`; `Potted Plants`. `frontend/src/data/business.js:38-50`.

Clients exact: `Alexander Forbes`; `China Airlines`; `Brides`; `CITAM`; `Human Capital Synergies (HCS) Africa`; `Outdoor Occasions`; `PTA Bank`; `The Panari Hotel Nairobi`; `Tetra Pak`; `Strathmore University`; `Neptune Hotels`; `EBARA`; `Zamara`; `ECU Worldwide`. `frontend/src/data/business.js:51-66`.

Markers: `[EDIT]` NOT FOUND; `[SAMPLE]` NOT FOUND; TODO `// TODO: Replace the WhatsApp handoff with a backend inquiry API when one is available.` `frontend/src/components/forms/InquiryForm.jsx:139`; FIXME NOT FOUND.

Reviews are always rendered from `src/data/reviews.js`; no `SHOW_REVIEWS` or similar flag found. `frontend/src/components/sections/Reviews.jsx:1-60`.

## 9. THEME AND STORAGE

| Key | Storage | Purpose |
|---|---|---|
| `orchid-florist-cart` | `localStorage` | Stores `{ items }` cart state | `frontend/src/context/CartContext.jsx:9,29-35,101-103` |
| `orchid-theme` | `localStorage` | Stores `"light"` or `"dark"` theme | `frontend/src/context/ThemeContext.jsx:4,8-20,43`, `frontend/index.html:25-37` |
| `orchid-admin-token` | `sessionStorage` | Stores demo or real admin token | `frontend/src/api.js:4,10,47,79`; `frontend/src/App.jsx:59`; `frontend/src/pages/admin/AdminLogin.jsx:18`; `frontend/src/pages/admin/AdminLayout.jsx:22` |

No other application storage keys found. Theme attribute on `<html>`: `document.documentElement.dataset.theme = theme`, producing `data-theme="light"` or `data-theme="dark"`. `frontend/src/context/ThemeContext.jsx:27-33`; `frontend/index.html:25-37`.

## 10. EXTERNAL RESOURCES

| Resource | Exact URL | Usage |
|---|---|---|
| Google Fonts preconnect | `https://fonts.googleapis.com` | `frontend/index.html:10` |
| Google Fonts static preconnect | `https://fonts.gstatic.com` | `frontend/index.html:11` |
| Google Fonts stylesheet | `https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;1,300;1,400&family=Manrope:wght@300;400;500;600;700&display=swap` | `frontend/index.html:12-15` |
| Google Maps directions | `https://www.google.com/maps/dir/?api=1&destination=-1.2634768,36.760336` | `frontend/src/components/sections/Contact.jsx:94` |
| Google Maps embed | `https://www.google.com/maps?q=-1.2634768,36.760336&z=15&output=embed` | `frontend/src/components/sections/Contact.jsx:127` |
| Google Maps short link | `https://maps.app.goo.gl/42CTSVhnewyqn6Tr5` | `frontend/src/components/sections/Contact.jsx:133` |
| Facebook | `https://www.facebook.com/` | `frontend/src/data/business.js:34-37` |
| WhatsApp | `https://wa.me/{digits}?text={encodeURIComponent(message)}` | `frontend/src/utils/whatsapp.js:16` |
| API default | `http://localhost:8000` | `frontend/src/api.js:2` |

No external script CDN or third-party image CDN is referenced. Product/API images use local paths or `API_BASE_URL` from `frontend/src/api.js:114-118`.

## 11. CHECKS AGAINST THE BACKEND GUIDE

- **Is there a product field named detail, description or something else?** YES. The fields used are `description` and `includes`; no product field named `detail` is found. `frontend/src/data/products.js:7-8,60,69,78`, `frontend/src/pages/admin/ProductsPage.jsx:176-177`.
- **Is price stored as a number or a string like `KSh 4,800`?** YES for fallback data and admin payload. `products.js` prices are numbers such as `4500`; live API payload expectation is UNCLEAR, but the frontend converts admin price input with `Number(...)` and live products are used with `Number(item.price)`. `frontend/src/data/products.js:5,13,21`, `frontend/src/pages/admin/ProductsPage.jsx:82-84`, `frontend/src/context/CartContext.jsx:19-21`.
- **Do products have a slug or id used for routing?** YES. Products have `id`; admin creates it by slugifying the product name if no ID exists. No product detail route exists. `frontend/src/data/products.js:4,12,20`, `frontend/src/pages/admin/ProductsPage.jsx:16-21,82`, `frontend/src/App.jsx:75-76`.
- **Are products grouped by occasion, flower type or colour anywhere?** NO. They are grouped only by `category: "bouquet"` or `category: "package"`; no occasion, flower type or colour product grouping field is found. `frontend/src/components/sections/Shop.jsx:10-15`, `frontend/src/pages/admin/ProductsPage.jsx:137-140`.
- **Is the inquiry form's occasion field a single list, or is there also a service field?** YES, a single `occasion` select exists. A separate `service` field is NOT FOUND. `frontend/src/components/forms/InquiryForm.jsx:212-236`.
- **Does the frontend need pagination for any list?** NO. Product, portfolio, review, and admin list rendering all map the full arrays; no pagination parameters or controls were found. `frontend/src/components/sections/Shop.jsx:42-55`, `frontend/src/components/sections/Portfolio.jsx:48-58`, `frontend/src/components/sections/Reviews.jsx:48-60`, `frontend/src/pages/admin/ProductsPage.jsx:144-158`.
- **Does any component expect fields the backend guide does not mention?** UNCLEAR. Backend guide is not present in the frontend workspace context. Frontend expects `id`, `name`, `price`, `image`, `description`, `category`, `includes`, `access_token`, `email`, and image upload result `image`. `frontend/src/api.js:68-112`, `frontend/src/pages/admin/ProductsPage.jsx:80-84`.
- **Is there anything that depends on cookies, CORS or credentials: `include`?** YES for CORS/config needs. The frontend uses a configurable API origin and no `credentials: "include"`; auth is supplied in `Authorization` header and session token in `sessionStorage`. No cookie dependency is found. `frontend/src/api.js:1-20`, `frontend/src/api.js:10-16`.
- **Are there hard-coded URLs to localhost or to an API?** YES. `VITE_API_URL` defaults to `http://localhost:8000`; API paths are hard-coded under `/api/...`. `frontend/src/api.js:1-2,73,91,94,101,103,107,112`.

## 12. PROBLEMS SPOTTED

- Missing product images: 9 of 9 file paths from `src/data/products.js` are absent under `frontend/public/images/bouquets` and `frontend/public/images/packages`; ProductCard substitutes a placeholder after image load failure. `frontend/src/components/shop/ProductCard.jsx:31-46`, `frontend/src/data/products.js:6-75`.
- Missing portfolio images: all 6 paths under `src/data/portfolio.js` are absent under `frontend/public/images/portfolio`; Portfolio substitutes placeholders after load failure. `frontend/src/components/sections/Portfolio.jsx:5-31`, `frontend/src/data/portfolio.js:5-35`.
- Missing story image: `/images/story/orchid-florist-story.jpg` is absent; OurStory substitutes a placeholder after load failure. `frontend/src/components/sections/OurStory.jsx:3-26`.
- Empty components: `MpesaPayment.jsx`, `OrderConfirmation.jsx`, `OrdersPage.jsx`, `InquiriesPage.jsx`, `ReviewsModeration.jsx`, and `OrderDetail.jsx` contain no implementation. `frontend/src/components/shop/MpesaPayment.jsx`, `frontend/src/components/shop/OrderConfirmation.jsx`, `frontend/src/pages/admin/OrdersPage.jsx`, `frontend/src/pages/admin/InquiriesPage.jsx`, `frontend/src/pages/admin/ReviewsModeration.jsx`, `frontend/src/pages/admin/OrderDetail.jsx`.
- `StickyMobileBar.jsx` is not imported or mounted anywhere in `App.jsx` or other mounted components. `frontend/src/App.jsx:1-20`, `frontend/src/components/layout/StickyMobileBar.jsx:12-35`.
- No route is defined for `/admin/login`; it is reached only as a textual navigation target under the `/admin/*` wildcard because unauthenticated `AdminArea` renders `AdminLogin`. `frontend/src/App.jsx:75-76`, `frontend/src/pages/admin/AdminLogin.jsx:36,66`, `frontend/src/pages/admin/AdminLayout.jsx:24`.
- In `AdminArea`, any authenticated `/admin/*` path renders `ProductsPage`; no nested routes exist for orders, inquiries or review moderation. `frontend/src/App.jsx:55-76`, `frontend/src/pages/admin/AdminLayout.jsx:28-42`.
- The live catalogue fetch failure leaves `fallbackProducts` in state and shows `The live catalogue is unavailable. Showing the saved sample products instead.` `frontend/src/context/ProductsContext.jsx:11-15,23-37`, `frontend/src/components/sections/Shop.jsx:46-51`.
- A TODO comment exists for inquiry backend replacement: `// TODO: Replace the WhatsApp handoff with a backend inquiry API when one is available.` `frontend/src/components/forms/InquiryForm.jsx:139`.
- Storage and theme read/write failures only warn through `console.warn`; no UI fallback beyond default light/cart-empty values. `frontend/src/context/CartContext.jsx:37,103`, `frontend/src/context/ThemeContext.jsx:15,45`, `frontend/index.html:25-37`.
- API wrapper 401 redirects by assigning `/admin/login`, while React Router declares no separate route for `/admin/login`. `frontend/src/api.js:45-50`, `frontend/src/App.jsx:75-76`.
- Product image upload UI says `max 5 MB`, but the code does not validate file size. `frontend/src/pages/admin/ProductsPage.jsx:169`.
- Product save UI disables until `editingProduct.image` is present. `frontend/src/pages/admin/ProductsPage.jsx:177-178`.
- Review form name and star/text fields rely on custom submit validation but do not use HTML `required` attributes. `frontend/src/components/forms/ReviewForm.jsx:18-23,74-116`.
- Inquiry form uses `noValidate`, so custom validation fully controls submit; browser native constraints are not used for submit. `frontend/src/components/forms/InquiryForm.jsx:179-181`.
- Facebook URL is generic `https://www.facebook.com/`, not a page-specific URL. `frontend/src/data/business.js:34-37`.
- The order “Send Order List via WhatsApp” link does not include calculated delivery fees; cart explicitly says fees are confirmed via WhatsApp. `frontend/src/components/shop/CartDrawer.jsx:58-68,171`.
- No duplicate business name spelling was found; exact name appears as `Orchid Event Planners`, while the admin brand is `ORCHID EVENT DECORATORS & FLORISTS`. `frontend/src/data/business.js:4`, `frontend/src/pages/admin/AdminLogin.jsx:36-39`.

**Files read: 46**
