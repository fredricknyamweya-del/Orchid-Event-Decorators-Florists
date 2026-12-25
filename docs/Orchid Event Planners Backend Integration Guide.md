# Orchid Event Decorators & Florists: Backend Team Guide

The backend is a Flask REST API that serves the product catalogue and one admin account to the React storefront. Orders, inquiries and reviews have no API: they leave the site as prefilled WhatsApp messages. Source: the project README. Items marked **Confirm** need checking against the code.

## 1. Current scope

The backend serves the product catalogue and admin sign-in. Everything else on the site is static or goes through WhatsApp.

| Area | Status | Notes |
| --- | --- | --- |
| Storefront | Built (React, single page) | Home, Shop, Portfolio, Our Story, Inquiry, Contact, Reviews |
| Product catalogue API | Built | Create, read, update, delete and image upload. Live data replaces the fallback in `products.js` |
| Admin sign-in | Built | One admin account defined in environment variables |
| Cart and ordering | Built in the frontend | The cart stays in the browser; the order leaves as a prefilled WhatsApp message |
| Inquiry and review forms | Frontend only | Open prefilled WhatsApp messages. No API, nothing is stored |
| Portfolio, business facts, sample reviews | Static frontend files | `portfolio.js`, `business.js`, `reviews.js` |
| Payments | Not planned | Delivery fees and payment are agreed on WhatsApp |
| Customers, inquiries, orders, reviews, multiple admins | Not built | Designed in `docs/ERD.mermaid` for a later phase |

## 2. Stack and setup

| Layer | Technology | Source |
| --- | --- | --- |
| Frontend | React ^19, React Router DOM ^7, Vite ^7, Tailwind CSS ^4 | `frontend/package.json` |
| Frontend tests | Vitest, Testing Library | `frontend/package.json` |
| Backend | Python 3.12, Flask, Flask-CORS | `backend/Pipfile`, `requirements.txt` |
| Data access | SQLAlchemy >=2.0, Alembic | `backend/app/core/database.py` |
| Database | SQLite by default, PostgreSQL through `DATABASE_URL` | `backend/app/core/config.py` |
| Authentication | PyJWT, bcrypt | `backend/app/routers/auth.py` |

Node.js 20 or newer is required for the frontend. Backend commands, run in `backend/`:

```bash
flask --app app.main run --debug --port 8000   # start the API
alembic upgrade head                            # apply migrations
python scripts/seed.py                          # load the initial products
pytest                                          # tests
ruff check .                                    # lint
```

**Backend environment (optional repository-root `.env` or environment variables)**

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `DATABASE_URL` | No | `sqlite:///./orchid.db` | SQLAlchemy database URL |
| `SECRET_KEY` | Production | temporary per-process key in development | Signs and verifies HS256 admin tokens |
| `ADMIN_EMAIL` | Production | empty; admin login unavailable | The only accepted admin email |
| `ADMIN_PASSWORD_HASH` | Production | empty; admin login unavailable | bcrypt hash of the admin password |
| `FRONTEND_ORIGIN` | No | `http://localhost:5173` | Configured frontend origin; loopback origins are also allowed outside production |
| `UPLOAD_DIR` | No | `uploads` | Folder for uploaded product images |

No `.env` is needed for local development. Production startup fails if
`SECRET_KEY`, `ADMIN_EMAIL` or `ADMIN_PASSWORD_HASH` is empty.

**Frontend environment (`frontend/.env`)**

| Variable | Default | Purpose |
| --- | --- | --- |
| `VITE_API_URL` | `http://localhost:8000` | Base URL of the Flask API |
| `VITE_WHATSAPP_NUMBER` | `254726794785` (business data) | WhatsApp number, digits only |
| `VITE_DEMO_AUTH` | demo mode on | Set exactly to `false` to use backend authentication |

## 3. Frontend routes

Routing runs in the browser with React Router. The Flask server only needs to return `index.html` for unknown paths.

| Route | Screen | Behaviour |
| --- | --- | --- |
| `/` | Storefront | Public single-page site |
| `/admin/login` | Admin login | Shows the login form without a token. With a token it redirects to `/admin` |
| `/admin` | Catalogue manager | Shows the login form without a token |
| `/admin/*` | Catalogue manager | Same as `/admin` |
| any other path | Redirect | Sends the user to `/` |

Storefront section anchors: `#home`, `#shop`, `#portfolio`, `#story`, `#inquiry`, `#contact`, `#reviews`.

In production Flask can serve `frontend/dist` with a single-page fallback, so direct visits to `/admin` and `/admin/login` return `index.html`. Paths under `/api` and `/uploads` must stay with Flask.

## 4. Authentication flow

Admin access uses one account defined in environment variables and a short-lived signed session cookie. The session JWT is `HttpOnly` and is never exposed to JavaScript or browser storage. Older bearer-token examples in this guide are superseded by this cookie contract and `docs/API.md`.

1. The admin opens `/admin` or `/admin/login`. The frontend checks the `HttpOnly` session cookie with `GET /api/auth/me`.
2. The frontend sends `POST /api/auth/login` with the email and password.
3. The backend compares the email with `ADMIN_EMAIL` and the password with `ADMIN_PASSWORD_HASH` (bcrypt). On success it sets an eight-hour `HttpOnly` session cookie and a separate CSRF cookie.
4. The browser sends the session cookie automatically. The frontend keeps only the CSRF token in memory and sends it as `X-CSRF-Token` on protected writes.
5. `GET /api/auth/me` verifies the session and restores the CSRF value after reload.
6. `POST /api/auth/logout` revokes the session server-side and expires both cookies.
7. Any `401` response returns the admin to `/admin/login`.

**Demo mode is off by default.** `VITE_DEMO_AUTH=true` explicitly enables read-only preview sign-in in development; production builds always use the backend.

**Creating the admin account:** generate a bcrypt hash of the chosen password with `backend/scripts/hash_password.py`, then set `ADMIN_EMAIL`, `ADMIN_PASSWORD_HASH` and a long random `SECRET_KEY` in the root `.env.example` copy. There is no sign-up and no password reset; changing the password means generating a new hash.

Login request and response:

```json
POST /api/auth/login
{ "email": "admin@example.com", "password": "<password>" }

200 OK
{ "ok": true, "csrf_token": "<csrf-token>" }
Set-Cookie: orchid_admin_session=<signed-jwt>; HttpOnly; SameSite=Lax; Path=/
```

Sign-in check:

```json
GET /api/auth/me   (Cookie: orchid_admin_session=<signed-jwt>)

200 OK
{ "email": "admin@example.com", "csrf_token": "<csrf-token>" }
```

## 5. API contracts

Base URL: `VITE_API_URL`, or `http://localhost:8000` in development. Protected routes use the session cookie; admin writes also require `X-CSRF-Token`.

| Method | Path | Auth | Request body | Success response |
| --- | --- | --- | --- | --- |
| GET | `/health` | No | none | `200 { "status": "ok" }` |
| POST | `/api/auth/login` | No | `{ email, password }` | `200 { ok, csrf_token }` plus cookies |
| GET | `/api/auth/me` | Session cookie | none | `200 { email, csrf_token }` |
| GET | `/api/products` | No | none | `200`, array of ProductRead |
| POST | `/api/products` | Session + CSRF | ProductInput | `201`, ProductRead |
| PUT | `/api/products/{product_id}` | Session + CSRF | ProductInput | `200`, ProductRead |
| DELETE | `/api/products/{product_id}` | Session + CSRF | none | `204` |
| POST | `/api/products/images` | Session + CSRF | multipart form, field `image` | `{ "image": "/uploads/<filename>" }` |

ProductInput and ProductRead have the same shape:

```json
{
  "id": "classic-red-roses",
  "name": "Classic Red Roses",
  "category": "bouquet",
  "price": 4500,
  "image": "/uploads/example.jpg",
  "description": "A timeless gathering of richly coloured red roses.",
  "includes": null
}
```

| Field | Type | Rule |
| --- | --- | --- |
| `id` | string | 2 to 80 characters, lowercase slug, pattern `^[a-z0-9]+(?:-[a-z0-9]+)*$`. Chosen by the client and used as the primary key |
| `name` | string | 2 to 120 characters |
| `category` | string | Exactly `bouquet` or `package` |
| `price` | integer | 0 to 10,000,000, whole Kenya shillings |
| `image` | string | 1 to 500 characters, usually an `/uploads/...` path |
| `description` | string | 2 to 500 characters |
| `includes` | array or null | Up to 12 strings. Used for package contents, `null` for bouquets |

**Behaviour to implement and confirm**

- `GET /api/products` is public and returns the whole catalogue as a plain array. The storefront replaces its fallback list with this response.
- `PUT` replaces the whole product. The frontend always sends every field.
- Image upload accepts JPEG, PNG, WebP and GIF, up to 5 MB. Files are saved in `UPLOAD_DIR` and served from `/uploads`.
- Reject the id `images`, because `POST /api/products/images` shares the same prefix as product ids.
- A duplicate `id` on create should return `409`. **Confirm** what the code returns today.
- A `401` on any admin call makes the frontend clear its token and return to `/admin/login`.
- The README does not define an error body. **Confirm** what Flask returns for 400, 404, 409 and 422, and document it in `docs/API.md`.

**CORS:** the configured origin (`FRONTEND_ORIGIN`) is allowed in all environments. Outside production, HTTP `localhost` and `127.0.0.1` origins on any port are also allowed for local development. Credentials are allowed; methods are GET, POST, PUT, PATCH and DELETE, with OPTIONS preflight; allowed headers are `Authorization`, `Content-Type` and `X-CSRF-Token`.

**Not exposed:** the backend has no endpoints for inquiries, orders, payments, or review submission and moderation. Those frontend actions open WhatsApp links.

## 6. Standard formats

### 6.1 Phone numbers

WhatsApp links use digits only, with the country code and no plus sign. The default business number is `254726794785`. Use the same format for any phone field the API adds later.

- **Stored format:** digits only. Canonical Kenyan pattern `^254[17][0-9]{8}$` (254, then 7 or 1, then 8 digits).
- **WhatsApp link:** `https://wa.me/<digits>?text=<URL-encoded message>`

Normalise before validating:

1. Trim, then remove spaces, dashes, dots and brackets.
2. Remove a leading `+`.
3. If the number starts with `0`, replace the `0` with `254`.
4. If it has 9 digits and starts with 7 or 1, add `254` in front.
5. Validate against the canonical pattern; otherwise reject with a validation error.

| Input | Stored | Displayed |
| --- | --- | --- |
| `0712 345 678` | `254712345678` | +254 712 345 678 |
| `0112345678` | `254112345678` | +254 112 345 678 |
| `+254 712-345-678` | `254712345678` | +254 712 345 678 |
| `712345678` | `254712345678` | +254 712 345 678 |
| `07123` | rejected | not applicable |

### 6.2 Admin password

The API never receives a new password. It stores only a bcrypt hash in `ADMIN_PASSWORD_HASH`, so these rules apply when the password is chosen and hashed.

- Minimum 12 characters, maximum 72 bytes (bcrypt ignores anything longer).
- At least one uppercase letter, one lowercase letter, one digit and one special character.
- Allowed special characters: `! @ # $ % ^ & * ( ) - _ = + [ ] { } ; : , . ? / ~`
- No leading or trailing spaces, and not a common password.
- Hash with bcrypt, cost 12 or higher. Never commit the password or the hash to the repository.
- If admin passwords ever become changeable through the API, enforce these rules on the server and return specific errors such as `too_short`, `missing_uppercase`, `missing_digit` and `missing_special`.

### 6.3 Other fields

| Field | Rule |
| --- | --- |
| Email | Valid address, trimmed, lowercased, maximum 254 characters |
| Money | Integer Kenya shillings, never decimals. The frontend shows `KSh 4,800` |
| Product id | Lowercase slug as in section 5 |
| Dates and times | ISO 8601, stored in UTC. The same-day delivery cut-off of 12:00 uses Africa/Nairobi time and is applied in the frontend |
| Images | JPEG, PNG, WebP or GIF, maximum 5 MB, check the real file content, not only the extension |
| Free text | Plain text only. The frontend never renders it as HTML |

## 7. Frontend data and storage

The storefront works without the API: it shows fallback data from static files and swaps in the live product list when `/api/products` answers.

| File or key | Where | Contents |
| --- | --- | --- |
| `frontend/src/data/products.js` | Code | Fallback catalogue, replaced by the live `/api/products` response |
| `frontend/src/data/portfolio.js` | Code | Portfolio entries |
| `frontend/src/data/reviews.js` | Code | Sample reviews, always rendered |
| `frontend/src/data/business.js` | Code | Business facts and the default WhatsApp number |
| `orchid-florist-cart` | localStorage | `{ "items": [...] }` |
| `orchid-theme` | localStorage | `light` or `dark` |
| `orchid_admin_session` | HttpOnly cookie | Signed, revocable admin session; inaccessible to JavaScript; eight-hour lifetime |
| `orchid_csrf` | Cookie | Double-submit CSRF value; sent in `X-CSRF-Token` for protected writes |

- Product `category` values are exactly `bouquet` and `package`.
- WhatsApp messages (product, cart, inquiry, review) are built in the browser and URL-encoded. Delivery fees are not calculated or stored anywhere; they are confirmed in the WhatsApp conversation.
- **Confirm** what each cart item stores. If it stores a copy of the product, a later price change in the admin will not reach carts that already exist.

## 8. Database

The default database is SQLite at `sqlite:///./orchid.db`. Set `DATABASE_URL` to a PostgreSQL URL for hosted use. There is one table today.

**products**

| Column | Type | Constraints |
| --- | --- | --- |
| `id` | String(80) | Primary key (the product slug) |
| `name` | String(120) | Not null |
| `category` | String(20) | Not null, indexed |
| `price` | Integer | Not null |
| `image` | String(500) | Not null |
| `description` | String(500) | Not null |
| `includes` | JSON | Nullable |
| `created_at` | DateTime with time zone | Default UTC now |
| `updated_at` | DateTime with time zone | UTC, updated on change |

The README says the API creates this table on startup and also asks for `alembic upgrade head`. Use one method only (Alembic is recommended). **Confirm** which one the code uses.

The larger design (customers, inquiries, reviews, delivery areas, site content, media, audit log) is in `docs/ERD.mermaid`. None of it is built yet.

## 9. Deployment and operations

- **Frontend:** run `npm run build`. Flask can serve `frontend/dist` with a single-page fallback.
- **API server:** run Flask behind a production WSGI server such as Gunicorn, over HTTPS.
- **Database:** use managed PostgreSQL and set `DATABASE_URL`.
- **Uploads:** `UPLOAD_DIR` must be on persistent storage. Many hosts wipe local disks on every deploy, which would delete every product image.
- **Frontend variables:** set `VITE_API_URL` to the public API address. Backend auth is the default; demo mode is an explicit development-only opt-in.
- **CORS:** set `FRONTEND_ORIGIN` to the exact public frontend origin. If Flask serves the frontend too, the origin is the same site.
- **Secrets:** keep `SECRET_KEY`, `ADMIN_EMAIL` and `ADMIN_PASSWORD_HASH` in the host's environment settings, never in the repository.
- **Checks before each release:** `pytest`, `ruff check .`, `npm test`, `npm run lint` and `npm run build` should pass.
- Further notes are in `docs/DEPLOYMENT.md`.

## 10. Risks and recommendations

Ordered by importance.

1. **Demo login is opt-in.** `VITE_DEMO_AUTH=true` enables preview mode only in development; production builds always use the backend.
2. **Session token is HttpOnly.** JavaScript cannot read the admin session cookie. Keep a strict Content-Security-Policy because XSS can still perform requests from the page; the separate CSRF value exists only in memory and the CSRF cookie.
3. **No login throttling is documented.** Limit login attempts (for example 5 per minute per IP), return the same error for a wrong email or password, and compare in constant time.
4. **Weak secrets break everything.** Use a random `SECRET_KEY` of at least 32 bytes and never reuse it between environments.
5. **Product id rules.** Reject the reserved id `images`, return `409` for a duplicate id, and do not allow the id to change on update because it is the primary key.
6. **Schema management.** Choose Alembic or startup table creation, not both. Production should only run Alembic migrations.
7. **Uploads.** Use persistent storage or an object store such as S3 or Cloudinary, verify the real file type, save under random file names, serve with `X-Content-Type-Options: nosniff`, and delete the old file when a product image is replaced or the product is deleted.
8. **Price drift.** Carts live in the browser, so an old cart can hold an old price. The frontend should re-read prices from `/api/products` before it builds the WhatsApp message.
9. **Sample reviews are always shown.** Real customers would read made-up reviews as real. Remove or clearly label them before launch.
10. **Error format and versioning.** Agree one JSON error shape (for example `{ "error": { "code", "message", "details" } }`), document it, and consider a `/api/v1` prefix before more endpoints are added.
11. **Lists.** The product list has no pagination, which is fine for a small catalogue. Add `page` and `page_size` if it grows past a few hundred items.
12. **Privacy.** If inquiries or reviews move to the API, customer names and phone numbers become personal data under Kenya's Data Protection Act 2019. Restrict access, avoid logging them and plan deletion on request.

## 11. Open questions

1. Is Flask the final backend framework? Earlier designs used FastAPI, and the README now says Flask.
2. What JSON body does the API return for errors, and what status codes does it use for a duplicate product id and for an image upload?
3. Does the frontend call `/api/auth/me`, and is a logout endpoint needed?
4. What does a cart item store: the product id and quantity, or a copy of the product?
5. Should products gain `status` (draft or published), `is_sold_out`, sort order and several images? The current table has none of these.
6. When should inquiries and reviews move from WhatsApp links to API endpoints? The ERD in `docs/ERD.mermaid` is ready for that phase.
7. Which name is final on the site: Orchid Event Decorators & Florists (README) or Orchid Event Planners (company profile)?
8. Where will Flask, the database and the uploads folder be hosted in production?
9. Will one admin account be enough, or are separate editor accounts needed?
