# Orchid Event Decorators & Florists

A React storefront and Flask catalogue for a Nairobi florist. Customers browse bouquets and gift packages, build a cart, and continue to the florist through a prefilled WhatsApp message. There is no in-app card or M-Pesa payment flow; delivery fees and final payment are confirmed through WhatsApp.

## Features

- Single-page storefront with Home, Shop, Portfolio, Our Story, Inquiry, Contact, and Reviews sections
- Bouquets and gift-package catalogue tabs
- Persistent browser cart with quantity controls and a WhatsApp order message
- Same-day delivery cut-off at 12:00 noon in `Africa/Nairobi`
- Inquiry and review forms that open prefilled WhatsApp messages
- Google Maps location, phone, email, and WhatsApp contact actions
- Light/dark theme persisted in `localStorage`
- Admin sign-in and product catalogue management
- Flask REST product and image APIs backed by SQLAlchemy
- SQLite defaults for local development and PostgreSQL support through `DATABASE_URL`

Admin authentication uses an `HttpOnly` session cookie; the session token is never exposed to JavaScript or browser storage. Development preview mode is disabled by default and can be explicitly enabled with `VITE_DEMO_AUTH=true`; it accepts any valid email and non-empty password, is read-only, and is unavailable in production.

For environment setup, startup order, CORS, uploads, admin credentials and troubleshooting, see [docs/CONNECTING.md](docs/CONNECTING.md).

## Tech Stack

| Layer | Technology | Source |
| --- | --- | --- |
| Frontend | React `^19.0.0`, React DOM `^19.0.0`, React Router DOM `^7.0.0` | `frontend/package.json` |
| Frontend build | Vite `^7.0.0`, `@vitejs/plugin-react` `^5.0.0` | `frontend/package.json`, `frontend/vite.config.js` |
| Styling | Tailwind CSS `^4.0.0`, PostCSS `^8.4.0` | `frontend/package.json`, `frontend/postcss.config.js` |
| Testing | Vitest `^5.1.2`, Testing Library | `frontend/package.json` |
| Backend | Python `3.12`, Flask, Flask-CORS | `backend/Pipfile`, `backend/requirements.txt` |
| Database | SQLAlchemy `>=2.0`, Alembic, SQLite by default or PostgreSQL | `backend/app/core/database.py`, `backend/app/core/config.py` |
| Authentication | PyJWT and bcrypt | `backend/app/routers/auth.py` |

Node.js `>=20` is required by `frontend/package.json`. Python `3.12` is declared in `backend/Pipfile`.

## Project Structure

```text
Orchid-Event-Decorators-Florists/
├── README.md
├── docs/
│   ├── API.md
│   ├── DATABASE.md
│   ├── DEPLOYMENT.md
│   ├── FRONTEND_AUDIT.md
│   └── CONNECTING.md
├── frontend/
│   ├── public/images/
│   │   ├── bouquets/
│   │   ├── hero/
│   │   ├── packages/
│   │   ├── portfolio/
│   │   └── story/
│   └── src/
│       ├── api.js
│       ├── App.jsx
│       ├── main.jsx
│       ├── components/
│       │   ├── forms/
│       │   ├── layout/
│       │   ├── sections/
│       │   ├── shop/
│       │   └── ui/
│       ├── context/
│       ├── data/
│       ├── hooks/
│       ├── pages/admin/
│       ├── tests/
│       └── utils/
└── backend/
    ├── alembic.ini
    ├── requirements.txt
    ├── Pipfile
    ├── scripts/seed.py
    ├── alembic/versions/
    ├── tests/
    └── app/
        ├── main.py
        ├── core/
        ├── models/
        ├── routers/
        ├── schemas/
        └── services/
```

## Prerequisites

- Node.js 20 or newer
- Python 3.12
- PostgreSQL 16 (local install or a hosted database such as Neon or Supabase)

## Getting Started

### 1. Clone the repository

```bash
git clone git@github.com:fredricknyamweya-del/Orchid-Event-Decorators-Florists.git
cd Orchid-Event-Decorators-Florists
```

### 2. Set up PostgreSQL

On macOS with Homebrew:

```bash
brew install postgresql@16
brew services start postgresql@16
createdb orchid
```

Or create a free hosted database and copy its connection string.

### 3. Backend

```bash
cd backend
```

No `.env` file is needed for local development. The backend uses SQLite and a
temporary signing key by default; admin login stays unavailable until admin
credentials are configured. To override settings, optionally copy
`../.env.example` to `../.env` and fill in the values.

Install dependencies with either tool:

```bash
pipenv install --dev        # using the Pipfile
# or
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

For configured admin access or production, generate `SECRET_KEY` with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Generate a bcrypt password hash with `python scripts/hash_password.py`, then set
`ADMIN_EMAIL`, `ADMIN_PASSWORD_HASH`, `SECRET_KEY`, and `DATABASE_URL` as
environment variables or in the optional root `.env`.
The maintenance commands `purge`, `anonymise`, and `orphan-files` require only a
migrated database and `DATABASE_URL`; production web startup requires all web
secrets. The API does not create tables at startup.
Apply the Alembic migration, seed missing fallback products, then start the API:

```bash
alembic upgrade head
python scripts/seed.py
flask --app app.main run --debug --port 8000
```

Visit `/admin` on the frontend to sign in. The admin can add products, change
prices and descriptions, upload product images, and remove catalogue listings.
Changes are saved in the backend database and appear in the storefront. Customer
inquiries and order requests are stored before WhatsApp follow-up; reviews stay
private until approved. Uploaded images are stored under `backend/uploads`; use
persistent storage for this directory when deploying. The admin token is
short-lived and kept for the current browser session only.

Create a local database backup from `backend/` with `python scripts/backup_database.py`.
See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for scheduled production backups and restore steps.

The API runs at http://localhost:8000.

### 4. Frontend

```bash
cd frontend
cp .env.example .env        # then fill in the values (see below)
npm install
npm run dev
```

The site runs at http://localhost:5173.

## Environment Variables

### Backend: optional root `.env` or environment variables

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `DATABASE_URL` | No | `sqlite:///instance/orchid_dev.db` | SQLAlchemy database URL |
| `SECRET_KEY` | Production | Temporary per-process key in development | Signs and verifies HS256 admin JWTs |
| `ADMIN_EMAIL` | Production | Empty; admin login unavailable | Only accepted admin email |
| `ADMIN_PASSWORD_HASH` | Production | Empty; admin login unavailable | bcrypt password hash for the admin |
| `FRONTEND_ORIGIN` | No | `http://localhost:5173` | Configured frontend origin; loopback origins are also allowed outside production |
| `UPLOAD_DIR` | No | `uploads` | Server-side product image directory |
| `BACKUP_DIR` | No | `backups` | Local database backup destination |
| `BACKUP_RETENTION_DAYS` | No | `30` | Local backup cleanup window |

Production startup fails if `SECRET_KEY`, `ADMIN_EMAIL`, or
`ADMIN_PASSWORD_HASH` is empty, or if `SECRET_KEY` is shorter than 32 characters.

### Frontend: `frontend/.env`

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `VITE_API_URL` | No | `http://localhost:8000` | Flask API base URL |
| `VITE_WHATSAPP_NUMBER` | No | `254726794785` in business data | International WhatsApp digits |
| `VITE_DEMO_AUTH` | No | Demo mode enabled | Set exactly to `false` to use backend authentication |
| `VITE_SITE_URL` | Production: Yes | `http://localhost:5173` | Public HTTPS origin for canonical and social URLs |

In Flask, set `SITE_URL` to the same public HTTPS origin. The backend defaults it to `http://localhost:5173` for development and logs a loud warning when production configuration has no `SITE_URL`.

For backend authentication, set `VITE_DEMO_AUTH=false` in `frontend/.env` and
restart Vite. Production frontend builds must also set `VITE_DEMO_AUTH=false`;
otherwise demo mode only stores the entered email in the current browser
session and does not validate credentials.

Never commit `.env` files. Only the `.env.example` files are tracked.

## Frontend Routes

| Route | Component | Behavior |
| --- | --- | --- |
| `/` | Storefront | Renders the single-page storefront |
| `/admin/login` | Admin login/admin redirect | Without `orchid-admin-token`, renders login; with a token, redirects to `/admin` |
| `/admin` | Admin catalogue | Renders login if unauthenticated; otherwise renders the product catalogue manager |
| `/admin/*` | Admin fallback | Renders login if unauthenticated; otherwise renders the product catalogue manager |
| `*` | Root redirect | Redirects unknown client routes to `/` |

Routing is handled in the React BrowserRouter on the frontend. The storefront section anchors are `#home`, `#shop`, `#portfolio`, `#story`, `#inquiry`, `#contact`, and `#reviews`.

## Social Preview Assets

The manifest declares the Orchid name, light theme background and theme color, and icon paths `/icons/icon-192.png` and `/icons/icon-512.png`. The following image files must be supplied before launch:

| Asset | Required size | Intended path |
| --- | --- | --- |
| OG fallback | `1200 × 630` px | `frontend/public/og-default.jpg` |
| Favicon | `32 × 32` px | `frontend/public/favicon-32x32.png` |
| Apple touch icon | `180 × 180` px | `frontend/public/apple-touch-icon.png` |
| Manifest icon | `192 × 192` px | `frontend/public/icons/icon-192.png` |
| Manifest icon | `512 × 512` px | `frontend/public/icons/icon-512.png` |

Product previews use the product upload or public product image when it exists; otherwise they use `/og-default.jpg`. Only the 1200 × 630 fallback and explicitly confirmed dimensions include OG width and height tags.

To test a link preview, send the public URL in WhatsApp and inspect the generated card, or paste the URL into the Facebook Sharing Debugger. Use one of the real public product URLs and refresh/rescrape after asset or metadata changes.

## API Endpoints

Base URL: `VITE_API_URL` or `http://localhost:8000`.

Authenticated endpoints expect:

```http
Authorization: Bearer <access_token>
```

### Health

| Method | Path | Auth | Success response |
| --- | --- | --- | --- |
| `GET` | `/health` | No | `{ "status": "ok" }` |

### Admin authentication

| Method | Path | Auth | Request body | Success response |
| --- | --- | --- | --- | --- |
| `POST` | `/api/auth/login` | No | `{ "email": "admin@example.com", "password": "..." }` | `{ "access_token": "...", "token_type": "bearer" }` |
| `GET` | `/api/auth/me` | Bearer | None | `{ "email": "..." }` |

Login JWTs expire after 8 hours. A `401` response removes the frontend session token and redirects an admin page to `/admin/login`.

### Products

| Method | Path | Auth | Request body | Success response |
| --- | --- | --- | --- | --- |
| `GET` | `/api/products` | No | None | `200`, `ProductRead[]` |
| `POST` | `/api/products` | Bearer | `ProductInput` | `201`, `ProductRead` |
| `PUT` | `/api/products/{product_id}` | Bearer | `ProductInput` | `200`, `ProductRead` |
| `DELETE` | `/api/products/{product_id}` | Bearer | None | `204` |
| `POST` | `/api/products/images` | Bearer | `multipart/form-data`, field `image` | `201`, `{ "image": "/uploads/<filename>" }` |

`ProductInput` and `ProductRead`:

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

- `id`: 2-80 characters, lowercase slug pattern `^[a-z0-9]+(?:-[a-z0-9]+)*$`; `images` is reserved
- `name`: 2-120 characters
- `category`: exactly `bouquet` or `package`
- `price`: whole-KES integer from `0` through `10_000_000`; floats, numeric strings, and booleans are rejected
- `image`: 1-500 characters
- `description`: 2-500 characters
- `includes`: `null` or an array of up to 12 non-empty strings, each at most 120 characters

All fields are required. Strings are trimmed and unknown fields are rejected. Product validation errors return `422` with field details. Products are listed as a plain array ordered by `created_at`, then ID. Create returns a `Location` header; duplicate IDs return `409`; ID changes on update return `422`.

Image uploads accept valid JPEG, PNG, WebP, and GIF content up to 5 MiB. The server checks file content rather than trusting the filename or client MIME type. Uploaded files receive random names and are served from `/uploads`; unreferenced upload files are removed when products are updated or deleted.

Errors use `{"error":{"code":"...","message":"...","details":[]}}` and also include a top-level `detail` string for the frontend client. Auth responses and admin writes are `no-store`; public product GET responses may be cached for 60 seconds. Login is limited to five attempts per IP per minute.

The backend does not expose inquiry, order, payment, or review submission/moderation endpoints. Those frontend actions use WhatsApp links.

## Frontend Data and Storage

- The fallback catalogue is in `frontend/src/data/products.js`.
- Portfolio entries are in `frontend/src/data/portfolio.js`.
- Sample reviews are in `frontend/src/data/reviews.js` and are always rendered.
- Business facts and the WhatsApp number are in `frontend/src/data/business.js`.
- Product category values are exactly `bouquet` and `package`.
- The live `/api/products` response replaces fallback products in the storefront.

| Key | Storage | Shape or purpose |
| --- | --- | --- |
| `orchid-florist-cart` | `localStorage` | `{ "items": [...] }` |
| `orchid-theme` | `localStorage` | `light` or `dark` |
| `orchid-admin-token` | `sessionStorage` | Backend JWT or `orchid-demo:` preview token |

## WhatsApp and Uploads

WhatsApp URLs use `https://wa.me/<digits>?text=<URL-encoded-message>`. The frontend reads `VITE_WHATSAPP_NUMBER` and falls back to `254726794785`. Delivery fees are not calculated or stored in the frontend and are confirmed during WhatsApp follow-up.

The Flask server allows the configured `FRONTEND_ORIGIN`; non-production also permits HTTP `localhost` and `127.0.0.1` origins on any port. CORS supports credentials, `GET/POST/PUT/PATCH/DELETE/OPTIONS`, and `Authorization/Content-Type/X-CSRF-Token`. Uploaded files are served from `/uploads` and should use a persistent `UPLOAD_DIR` in deployment.

## Database

The default development database is SQLite at `sqlite:///./orchid.db`. Set `DATABASE_URL` to a PostgreSQL URL for hosted deployments.

The `products` table is managed by Alembic and contains:

| Column | Type | Constraints |
| --- | --- | --- |
| `id` | String(80) | Primary key |
| `name` | String(120) | Not null |
| `category` | String(20) | Not null, indexed, restricted to `bouquet` or `package` |
| `price` | Integer | Not null, constrained to values greater than or equal to zero |
| `image` | String(500) | Not null |
| `description` | String(500) | Not null |
| `includes` | JSON | Nullable |
| `created_at` | DateTime with timezone | UTC default |
| `updated_at` | DateTime with timezone | UTC default, refreshed on SQLAlchemy update |

SQLite is the default local database. Set `DATABASE_URL=sqlite:///instance/orchid_dev.db` for development or `DATABASE_URL=postgresql+psycopg://...` for PostgreSQL 16+. Run migrations with `alembic upgrade head`; never use `create_all()`.

Test PostgreSQL locally with `docker compose -f docker-compose.postgres.yml up -d`, then set `TEST_DATABASE_URL=postgresql+psycopg://orchid:orchid@localhost:5432/orchid` and run pytest. PostgreSQL roles are provided in `deploy/postgres/roles.sql`.

| Difference | SQLite | PostgreSQL |
| --- | --- | --- |
| Primary identity | Integer variant for bigint | Bigint identity |
| CITEXT | Custom case-insensitive text | PostgreSQL CITEXT extension |
| JSON | JSON | JSONB |
| Timestamps | Aware UTC type decorator | Native timestamptz |
| Partial indexes | `sqlite_where` | `postgresql_where` |
| Regex/slug checks | Triggers plus application validator | PostgreSQL regex checks/triggers |
| Sequence | One-row counter in the same transaction | `order_ref_seq` |
| Notification claim | Atomic UPDATE/RETURNING | `FOR UPDATE SKIP LOCKED` |
| Database roles | Not applicable | Migrator, app, readonly roles |
| Migrations | Alembic batch mode | Native ALTER TABLE |

## Useful Commands

| Task | Command |
| --- | --- |
| Start frontend | `cd frontend && npm run dev` |
| Build frontend | `cd frontend && npm run build` |
| Preview frontend build | `cd frontend && npm run preview` |
| Test frontend | `cd frontend && npm test` |
| Watch frontend tests | `cd frontend && npm run test:watch` |
| Lint frontend | `cd frontend && npm run lint` |
| Start backend | `cd backend && flask --app app.main run --debug --port 8000` |
| Test backend | `cd backend && pytest` |
| Lint backend | `cd backend && ruff check .` |
| Run migrations | `cd backend && alembic upgrade head` |
| Create migration | `cd backend && alembic revision --autogenerate -m "description"` |
| Seed catalogue | `cd backend && python scripts/seed.py` |

## Deployment

- Frontend: run `npm run build` so `frontend/dist` is available.
- When `frontend/dist/index.html` exists, Flask serves static files and returns it for direct `/admin` and `/admin/login` visits. API, uploads, and health paths remain Flask routes.
- Deploy the Flask app with a production WSGI server such as Gunicorn. API and `/uploads` paths must remain handled by Flask rather than the frontend fallback.
- Database: use managed PostgreSQL and set `DATABASE_URL`.
- Uploaded images: persist `UPLOAD_DIR` across deployments.
- Frontend: set `VITE_API_URL` to the public API origin and `VITE_DEMO_AUTH=false` for backend authentication.
- CORS: set `FRONTEND_ORIGIN` to the exact public frontend origin.

See `docs/DEPLOYMENT.md` for additional notes.

## Git workflow

- `main` is always deployable
- Work on `dev` or short-lived feature branches, then merge into `main`
- Write clear commit messages, for example `Add cart drawer`

## Documentation

- `docs/API.md`: API documentation
- `docs/DATABASE.md`: database documentation
- `docs/DEPLOYMENT.md`: deployment documentation
- `docs/FRONTEND_AUDIT.md`: detailed frontend code audit
- `docs/CONNECTING.md`: clean-clone setup, frontend/backend connection, smoke checks, and troubleshooting
