# Orchid Event Decorators & Florists

A light e-commerce website for a Nairobi florist. Customers browse bouquets and gift packages, then **order via WhatsApp** with a prefilled message listing their items. There is no online payment: the florist confirms each order and agrees payment with the customer on WhatsApp.

## Features

- Mobile-first, single-page storefront: Home, Shop (bouquets and gift packages), Portfolio, Our Story, Inquiry, Contact and Reviews
- Cart side panel that sends the whole order to the florist with **Order via WhatsApp**
- "Shop Now" and "Order via WhatsApp" buttons on every product card
- Inquiry form for custom requests
- Customer reviews with admin approval
- Same-day delivery logic (orders before 12:00 noon, Africa/Nairobi time)
- Admin dashboard for managing catalogue products, prices, and images
- Inquiry notifications to the admin by email

The admin sign-in defaults to a temporary **client-side demo mode** until the
backend is ready. It accepts any valid email address with a non-empty password
and is not an authentication or security boundary. Do not use demo mode in
production.

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | React (Vite), JavaScript, Tailwind CSS |
| Backend | Python, FastAPI, SQLAlchemy, Alembic |
| Database | PostgreSQL |

## Project structure

```
Orchid-Event-Decorators-Florists/
├── README.md
├── .gitignore
├── docs/              API, database and deployment notes
├── frontend/          React app (src/components, context, hooks, pages/admin)
└── backend/           FastAPI app (app/routers, models, schemas, services)
```

## Prerequisites

- Node.js 20 or newer
- Python 3.12
- PostgreSQL 16 (local install or a hosted database such as Neon or Supabase)

## Getting started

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
cp .env.example .env        # then fill in the values (see below)
```

Install dependencies with either tool:

```bash
pipenv install --dev        # using the Pipfile
# or
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Generate a password hash for the one admin account, then set `ADMIN_EMAIL`,
`ADMIN_PASSWORD_HASH`, and a strong random `SECRET_KEY` in `backend/.env`.
The hash command is shown in `backend/.env.example`. The API creates its
catalogue table on startup. Add the initial products and start the API:

```bash
alembic upgrade head
python scripts/seed.py
uvicorn app.main:app --reload --port 8000
```

Visit `/admin` on the frontend to sign in. The admin can add products, change
prices and descriptions, upload product images, and remove catalogue listings.
Changes are saved in the backend database and appear in the storefront. Uploaded
images are stored under `backend/uploads`; use persistent storage for this
directory when deploying. The admin token is short-lived and kept for the
current browser session only.

The API runs at http://localhost:8000 and the interactive docs are at http://localhost:8000/docs.

### 4. Frontend

```bash
cd frontend
cp .env.example .env        # then fill in the values (see below)
npm install
npm run dev
```

The site runs at http://localhost:5173.

## Environment variables

### backend/.env

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection, e.g. `postgresql+psycopg://localhost/orchid` |
| `SECRET_KEY` | Long random string used to sign admin login tokens |
| `FRONTEND_ORIGIN` | Allowed CORS origin, e.g. `http://localhost:5173` |
| `SMTP_HOST` / `SMTP_PORT` / `SMTP_USER` / `SMTP_PASSWORD` | Email settings for admin alerts |
| `ADMIN_NOTIFY_EMAIL` | Where new inquiry alerts are sent |

### frontend/.env

| Variable | Purpose |
| --- | --- |
| `VITE_API_URL` | Backend URL, e.g. `http://localhost:8000` |
| `VITE_WHATSAPP_NUMBER` | Business WhatsApp number in international format, e.g. `2547XXXXXXXX` |
| `VITE_DEMO_AUTH` | Set to `false` to use backend authentication; defaults to `true` for local preview |

When the backend is ready, set `VITE_DEMO_AUTH=false` in `frontend/.env` and
restart Vite. Demo mode only stores the entered email in the current browser
session; it never validates credentials and must not be used for a deployed
admin dashboard.

Never commit `.env` files. Only the `.env.example` files are tracked.

## Useful commands

| Task | Command |
| --- | --- |
| Run backend tests | `cd backend && pytest` |
| Lint backend | `cd backend && ruff check .` |
| New migration | `cd backend && alembic revision --autogenerate -m "message"` |
| Run frontend tests | `cd frontend && npm test` |
| Lint frontend | `cd frontend && npm run lint` |
| Build frontend | `cd frontend && npm run build` |

## Deployment

- **Frontend:** build with `npm run build` and host the `dist/` folder on a static host such as Netlify or Vercel. Set `VITE_API_URL` to the live API.
- **Backend:** deploy the FastAPI app on a platform such as Render, Railway or Fly.io. Use `requirements.txt` for installs and run `alembic upgrade head` on each release.
- **Database:** use a managed PostgreSQL service.

See `docs/DEPLOYMENT.md` for details.

## Git workflow

- `main` is always deployable
- Work on `dev` or short-lived feature branches, then merge into `main`
- Write clear commit messages, for example `Add cart drawer`

## Documentation

- `docs/API.md`: endpoints and request and response shapes
- `docs/DATABASE.md`: tables and relationships
- `docs/DEPLOYMENT.md`: hosting and release steps
