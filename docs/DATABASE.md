# Database

The API uses SQLAlchemy 2.x and Alembic. SQLite is the local default; set `DATABASE_URL` to a PostgreSQL connection URL for hosted deployments. Schema creation and changes are managed only by Alembic. The Flask application and seed script do not call `create_all()`.

## Connection URLs

Local default:

```text
sqlite:///./orchid.db
```

PostgreSQL using psycopg:

```text
postgresql+psycopg://user:password@host/database
```

Keep database credentials in environment variables, not source control. The local SQLite URL is relative to the backend working directory when the documented commands are run from `backend/`.

## Products Table

The initial migration creates the `products` table:

| Column | SQLAlchemy type | Constraints |
| --- | --- | --- |
| `id` | `String(80)` | Primary key |
| `name` | `String(120)` | Not null |
| `category` | `String(20)` | Not null, indexed, CHECK is `bouquet` or `package` |
| `price` | `Integer` | Not null, CHECK is greater than or equal to zero |
| `image` | `String(500)` | Not null |
| `description` | `String(500)` | Not null |
| `includes` | `JSON`, nullable | Optional list of strings |
| `created_at` | `DateTime(timezone=True)` | Not null, UTC application default and database default |
| `updated_at` | `DateTime(timezone=True)` | Not null, refreshed on SQLAlchemy updates |

SQLite stores timestamps without a timezone-aware database type; SQLAlchemy uses UTC for application-generated values. PostgreSQL maps these columns to timezone-aware timestamp types and preserves timezone semantics. The category and price checks and the category index are supported on both databases.

## Migrations

Run migrations from `backend/`:

```bash
alembic upgrade head
```

The initial migration is `20261216_0001_create_products`. To roll the schema back completely in a local/test database:

```bash
alembic downgrade base
```

Create later migrations after changing SQLAlchemy models:

```bash
alembic revision --autogenerate -m "describe the schema change"
```

Review generated migrations before applying them. Run `alembic upgrade head` as a deployment pre-start or one-off command; application startup intentionally does not alter the schema.

## Seed Catalogue

After migrating, run:

```bash
python scripts/seed.py
```

The script reads bouquet and gift-package entries from `frontend/src/data/products.js`, maps them into the product schema, and inserts only IDs that are absent. It never replaces existing product edits. Running it repeatedly is safe. If the frontend source changes syntax beyond the supported object-literal catalogue structure, the script stops with a parsing error instead of inventing or overwriting data.

## Tests

Backend tests use a temporary SQLite database and apply Alembic migrations before exercising the API. They downgrade the test schema after the test session. To run them from `backend/`:

```bash
pytest
```
