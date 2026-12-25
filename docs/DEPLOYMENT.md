# Deployment on Render

This document describes the recommended Render deployment for the full Orchid application. It uses one Render Web Service for the React build and the Flask API, which keeps API calls and uploaded-image URLs on the same public origin.

## Architecture

```text
Browser
  -> https://<service>.onrender.com
       -> React SPA from frontend/dist
       -> /api/* handled by Flask
  -> /uploads/* handled locally in development only
  -> product images served through CloudFront from a private S3 bucket
       -> PostgreSQL database
Browser -> short-lived presigned POST -> private S3 staging bucket
```

When `frontend/dist/index.html` exists at startup, Flask serves its static files and provides the SPA fallback for client-side routes such as `/admin` and `/admin/login`. Requests under `/api/`, `/uploads/`, and `/health` remain Flask routes and are never sent to the SPA fallback.

## Prerequisites

- A GitHub repository containing this project
- A Render account
- A hosted PostgreSQL database
- The generated bcrypt hash for the one admin account
- A strong random value for `SECRET_KEY`

Generate the password hash locally:

```bash
cd backend && python scripts/hash_password.py
```

Keep the plain-text password out of source control and environment files checked into Git.

## 1. Create PostgreSQL

Create a PostgreSQL database in Render or use a hosted PostgreSQL provider.

Copy the internal or external database connection URL into `DATABASE_URL`. To use psycopg with SQLAlchemy, use a URL beginning with:

```text
postgresql+psycopg://...
```

For a database URL beginning with `postgresql://`, change the prefix to `postgresql+psycopg://`. Do not commit the database credentials.

## 2. Create the Render Web Service

In the Render dashboard:

1. Select **New > Web Service**.
2. Connect the GitHub repository.
3. Use the repository root as the root directory.
4. Select **Python** as the environment.
5. Set the build and start commands below.

### Build command

```bash
cd frontend && npm ci && npm run build && cd ../backend && pip install -r requirements.txt
```

Render must use Node.js 20 or newer. Set `NODE_VERSION=20` in the service environment if Render does not select a suitable Node version automatically.

### Start command

```bash
cd backend && gunicorn --workers 1 --bind 0.0.0.0:$PORT app.main:app
```

The start command requires `gunicorn` in `backend/requirements.txt`.
Keep one worker while login throttling uses in-process memory. This limiter resets on restart and is not shared across multiple workers or instances.

## 3. Configure Backend Environment Variables

Add these environment variables in the Render Web Service:

| Variable | Required | Example / value |
| --- | --- | --- |
| `DATABASE_URL` | Yes | `postgresql+psycopg://user:password@host/database` |
| `SECRET_KEY` | Yes | A long random string |
| `ADMIN_EMAIL` | Yes | `admin@example.com` |
| `ADMIN_PASSWORD_HASH` | Yes | Output of the bcrypt command above |
| `FRONTEND_ORIGIN` | Yes | `https://<service>.onrender.com` |
| `MEDIA_STORAGE_PROVIDER` | Yes | `s3` |
| `S3_REGION` | Yes | Region used by the media buckets |
| `S3_UPLOAD_BUCKET` | Yes | CloudFormation `UploadBucketName` output |
| `S3_ASSET_BUCKET` | Yes | CloudFormation `AssetBucketName` output |
| `CDN_BASE_URL` | Yes | CloudFormation `CdnBaseUrl` output |
| `MEDIA_UPLOAD_TTL_SECONDS` | No | `300` |
| `UPLOAD_DIR` | Local development only | `uploads` |
| `BACKUP_DIR` | Recommended | `/var/data/backups` when a disk is attached |
| `BACKUP_RETENTION_DAYS` | No | `30` |

`SECRET_KEY`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD_HASH` are required at startup. `SECRET_KEY` must contain at least 32 characters. `DATABASE_URL` defaults to `sqlite:///instance/orchid_dev.db`, `FRONTEND_ORIGIN` defaults to `http://localhost:5173`, and `UPLOAD_DIR` defaults to `uploads`. For production, configure PostgreSQL and S3/CloudFront; do not rely on the local upload directory for persistence.

Generate `SECRET_KEY` locally if needed:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Do not set `FRONTEND_ORIGIN` to `http://localhost:5173` on the hosted service. Set it to the exact public HTTPS origin of the deployed service. Do not include a trailing slash.

## 4. Build the Frontend for the Same Origin

For the combined deployment, set these frontend build variables in Render:

| Variable | Required | Value |
| --- | --- | --- |
| `VITE_DEMO_AUTH` | Yes | `false` |
| `VITE_API_URL` | No for same origin | Leave empty or set to the public service origin |
| `VITE_WHATSAPP_NUMBER` | No | International WhatsApp digits, such as `254726794785` |

If `VITE_API_URL` is empty, the frontend defaults to `http://localhost:8000`, which is not a valid production default. Set it to the public service origin, for example:

```text
VITE_API_URL=https://<service>.onrender.com
VITE_DEMO_AUTH=false
VITE_WHATSAPP_NUMBER=254726794785
```

Vite variables are compiled into the frontend build, so redeploy after changing them.

## 5. Initialize the Database

The schema is managed by Alembic; the Flask app does not create tables at startup. Run migrations as a Render pre-deploy/one-off command:

```bash
cd backend && alembic upgrade head
```

Seed the frontend fallback catalogue after migration. The seed is idempotent and inserts missing products without overwriting existing edits:

```bash
cd backend && python scripts/seed.py
```

Running the seed again inserts any missing catalogue IDs and leaves existing product edits untouched.

## 6. Configure Image Storage and CDN

Deploy the private upload bucket, private CloudFront origin bucket, distribution, and API access policy described in [IMAGE_STORAGE.md](IMAGE_STORAGE.md). Set the output values in the Render environment and attach the generated least-privilege S3 policy to the API's AWS principal. On a non-AWS host, keep AWS credentials only in the host's secret manager. Production now requires `MEDIA_STORAGE_PROVIDER=s3`; do not attach a Render disk for image persistence.

## 7. Back Up and Restore the Database

The backup utility writes a permission-restricted, timestamped backup and prunes files older than `BACKUP_RETENTION_DAYS`. SQLite uses the online backup API; PostgreSQL uses `pg_dump` in custom format. Install the PostgreSQL client tools where the backup command runs.

Run a backup manually from `backend/`:

```bash
python scripts/backup_database.py
```

Schedule that command daily on a trusted host with database access. Set `BACKUP_DIR` to a mounted persistent disk or copy completed backups to encrypted object storage; a file on the application’s ephemeral filesystem is not a backup. Keep the backup job’s database credentials in the host’s secret manager/environment, not in the repository.

This repository includes a daily GitHub Actions workflow at `02:17 UTC`. Configure these repository secrets: `BACKUP_DATABASE_URL` (prefer a read-only PostgreSQL account), `BACKUP_AWS_ACCESS_KEY_ID`, and `BACKUP_AWS_SECRET_ACCESS_KEY`. Configure these repository variables: `BACKUP_AGE_RECIPIENT` (the public `age` recipient), `BACKUP_AWS_REGION`, and `BACKUP_S3_BUCKET`. Apply an S3 lifecycle rule to expire the `orchid/` prefix after the desired retention period; enable bucket versioning and restrict access to the backup role. The workflow encrypts each dump with `age` before upload.

Restore requires an explicit confirmation and automatically creates a pre-restore backup first. Stop the application before restoring a SQLite database:

```bash
python scripts/restore_database.py /path/to/orchid-backup.dump --confirm-restore
```

For SQLite, pass the `.sqlite3` backup instead of `.dump`. For a GitHub Actions backup, decrypt it first using the matching private age key stored outside the repository:

```bash
age --decrypt --identity /secure/path/backup-age.key --output /tmp/orchid.dump /path/to/orchid.dump.age
python scripts/restore_database.py /tmp/orchid.dump --confirm-restore
```

For SQLite, restore a decrypted `.sqlite3` file. For PostgreSQL, install `pg_restore`. Verify the restored service and recent records before reopening traffic.

## 8. Verify the Deployment

Open these URLs, replacing the service name:

```text
https://<service>.onrender.com/health
https://<service>.onrender.com/api/products
https://<service>.onrender.com/admin
https://<service>.onrender.com/admin/login
```

Expected results:

- `/health` returns `{ "status": "ok" }`.
- `/api/products` returns a JSON array.
- `/admin` and `/admin/login` return the React application.
- Product API operations require the admin `HttpOnly` session cookie and CSRF header for writes.
- Inquiries and orders appear in **Admin > Requests** after submission.
- Pending reviews remain private until approved in **Admin > Reviews**.
- Newly uploaded product images load from the CloudFront URL returned by the product API. `/uploads/<filename>` is only used in local-storage mode.

The Flask SPA fallback is enabled only when `frontend/dist/index.html` exists at app startup. It serves the React index for `/admin` and `/admin/login`; `/api/*`, `/uploads/*`, and `/health` remain reserved for Flask. In production, product-image requests go directly to CloudFront.

Test admin login from `/admin/login`, then verify product creation, editing, deletion, and image upload.

## Alternative: Separate Frontend and Backend Services

The application can also run as two services:

- Backend Web Service: serves `/health`, `/api/*`, and Flask. `/uploads/*` is only used with local storage.
- Static frontend service: runs `npm ci && npm run build` and publishes `frontend/dist`.

For this arrangement:

- Set the backend `FRONTEND_ORIGIN` to the exact Static Site URL.
- Set `VITE_API_URL` to the backend HTTPS origin.
- Configure the frontend host for SPA fallback to `/index.html`.
- Configure S3/CloudFront as described in [IMAGE_STORAGE.md](IMAGE_STORAGE.md); no persistent app disk is needed for product images.

This option can cost more and requires CORS and cross-origin configuration. The combined Web Service is the simpler deployment for this repository.

## Post-Deploy Checks

- Confirm HTTPS URLs use no mixed HTTP resources.
- Confirm `VITE_DEMO_AUTH=false` was present in the frontend build environment.
- Confirm the database URL uses the production database, not local SQLite.
- Confirm no `.env` files or password hashes are committed.
- Confirm `/api/*` is not intercepted by a static-host rewrite. Product images should resolve from the configured CloudFront domain.
- Configure a custom domain and update `FRONTEND_ORIGIN`/`VITE_API_URL` if using a domain instead of the Render hostname.

## Troubleshooting

### Startup fails: required settings are missing

Set `SECRET_KEY`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD_HASH`. The app exits if any of these are empty.

### Login succeeds visually but API requests return `401`

Confirm `VITE_DEMO_AUTH=false`, the password hash matches the intended password, and `SECRET_KEY` is not changing between restarts.

### Browser reports CORS errors

Set `FRONTEND_ORIGIN` to the exact frontend origin. Include the scheme and no trailing slash. Redeploy after changing CORS settings.

### `/admin` returns the wrong page or 404

Confirm the frontend build completed and that `frontend/dist/index.html` exists. Recheck the build command and then redeploy.

### Image uploads fail or images return 404

Confirm `MEDIA_STORAGE_PROVIDER=s3`, both bucket names, the CloudFront base URL, and the API's S3 policy/role. For browser upload failures, confirm the staging bucket CORS origin exactly matches `FRONTEND_ORIGIN`; for image 403/404 responses, confirm the CloudFront distribution and private asset-bucket policy are deployed. `/uploads/*` is only expected to work in local-storage mode.

### Database connection fails

Convert the URL prefix to `postgresql+psycopg://`, confirm the network and credentials, and verify that SSL settings are accepted by the provider.

### Render spins down or returns a 502

Check the service logs and allow time for cold starts. A paid Render plan can reduce or remove idle sleep for the Web Service.

## Security Checklist

- Never commit `.env` files.
- Rotate `SECRET_KEY` if it may have been exposed.
- Use a strong admin password and bcrypt hash.
- Keep `VITE_DEMO_AUTH=false` in production.
- Restrict database access to the application network where supported.
- Back up PostgreSQL and any locally stored uploads used in development. Production product media is stored in S3; retain/version that bucket according to the media recovery policy.
- Use Render environment variables for secrets, not source-controlled files.

### Suggested Content Security Policy

Configure the hosting platform or reverse proxy to send a Content-Security-Policy header appropriate to the final frontend assets. A starting point that restricts scripts to the site itself and permits the footer map frame is:

```text
default-src 'self'; script-src 'self'; frame-src https://www.google.com; img-src 'self' data: blob: https:; style-src 'self' 'unsafe-inline'; font-src 'self' data: https:; connect-src 'self' https:
```

Review external image, font, API, and map origins before tightening or deploying the policy. Do not add third-party script origins unless the application explicitly requires them.
