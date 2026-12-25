# API Documentation

The Orchid API is implemented with Flask and SQLAlchemy. It provides admin authentication, product catalogue and review moderation, product image uploads, a health check, and static upload delivery.

## Base URL

- Local development: `http://localhost:8000`
- Render: use the public HTTPS URL of the Web Service, for example `https://orchid-api.onrender.com`

The frontend reads `VITE_API_URL` and defaults to `http://localhost:8000`. Do not add a trailing slash to `VITE_API_URL`.

## Authentication

Protected endpoints use the `orchid_admin_session` cookie. The browser sends it automatically with `credentials: "include"`; the cookie is `HttpOnly`, so JavaScript cannot read the session token. Mutating admin requests also require `X-CSRF-Token`, matched against the `orchid_csrf` cookie.

The frontend does not store the session token in local or session storage. Login returns a separate CSRF token for the current page; `GET /api/auth/me` restores it after reload. Demo authentication is opt-in with `VITE_DEMO_AUTH=true` in development only and is disabled in production.
The configured admin email is compared case-insensitively. Login is limited to five attempts per client IP per minute; a blocked request returns `429` and `Retry-After`.

## Health

### `GET /health`

Returns the API process health status.

Response: `200 OK`

```json
{
  "status": "ok"
}
```

## Admin Authentication

### `POST /api/auth/login`

Authenticates the one configured admin account and sets an eight-hour `HttpOnly` session cookie containing a signed JWT. The JWT is not returned in JSON.

Request:

```http
Content-Type: application/json
```

```json
{
  "email": "admin@example.com",
  "password": "your-password"
}
```

Response: `200 OK`

```json
{
  "ok": true,
  "csrf_token": "<csrf-token>"
}

Response headers also set `orchid_admin_session` (`HttpOnly`) and `orchid_csrf` (readable by the browser for the double-submit CSRF pattern), both with `Path=/` and configured `SameSite`/`Secure` attributes.
```

Errors:

| Status | Meaning |
| --- | --- |
| `422` | Missing JSON body or non-string email/password |
| `401` | Incorrect email or password |
| `429` | More than five login attempts in one minute; includes `Retry-After` |

### `GET /api/auth/me`

Returns the authenticated admin identity and restores the CSRF value used for protected writes.

Authentication: required.

Response: `200 OK`

```json
{
  "email": "admin@example.com",
  "csrf_token": "<csrf-token>"
}
```

Errors:

| Status | Meaning |
| --- | --- |
| `401` | Missing, malformed, expired, revoked, or invalid session cookie |

### `POST /api/auth/logout`

Requires an authenticated session cookie and matching `X-CSRF-Token`. Revokes the session server-side and expires both auth and CSRF cookies.

## Products

### Product Object

```json
{
  "id": "classic-red-roses",
  "name": "Classic Red Roses",
  "category": "bouquet",
  "price": 4500,
  "image": "/images/bouquets/classic-red-roses.jpg",
  "description": "A timeless gathering of richly coloured red roses.",
  "includes": null
}
```

| Field | Type | Rules |
| --- | --- | --- |
| `id` | string | Required; trimmed lowercase slug, 2-80 characters; `images` is reserved |
| `name` | string | Required; trimmed, 2-120 characters |
| `category` | string | Required; `bouquet` or `package` |
| `price` | integer | Required; whole KES, 0-10,000,000; numeric strings, floats, and booleans are rejected |
| `image` | string | Required; trimmed, 1-500 characters; may be an upload or `/images/...` path |
| `description` | string | Required; trimmed, 2-500 characters |
| `includes` | array or `null` | Required; maximum 12 trimmed, non-empty strings, each at most 120 characters |

All seven fields must be present. Unknown fields are rejected. Validation errors return `422` with field entries in `error.details`.

### `GET /api/products`

Lists all products as a plain array ordered by `created_at`, then `id`. The response may be cached for 60 seconds.

Authentication: not required.

Response: `200 OK`

```json
[
  {
    "id": "classic-red-roses",
    "name": "Classic Red Roses",
    "category": "bouquet",
    "price": 4500,
    "image": "/images/bouquets/classic-red-roses.jpg",
    "description": "A timeless gathering of richly coloured red roses.",
    "includes": null
  }
]
```

### `POST /api/products`

Creates a product.

Authentication: required.

Request:

```http
Content-Type: application/json
```

```json
{
  "id": "celebration-box",
  "name": "Celebration Box",
  "category": "package",
  "price": 9500,
  "image": "/uploads/example-image.jpg",
  "description": "A joyful gift set made for a special celebration.",
  "includes": ["Signature bouquet", "Gift box", "Handwritten message card"]
}
```

Response: `201 Created` with the created product object and a `Location: /api/products/{id}` header.

Errors:

| Status | Meaning |
| --- | --- |
| `401` | Missing or invalid bearer token |
| `422` | Invalid JSON or product field |
| `409` | A product with the supplied ID already exists |

### `PUT /api/products/{product_id}`

Updates an existing product. The `id` in the JSON body must match `{product_id}`; product IDs cannot be changed.

Authentication: required.

Request: the complete `Product` object as JSON.

Response: `200 OK` with the updated product object.

Errors:

| Status | Meaning |
| --- | --- |
| `422` | URL ID differs from the body ID or product validation fails |
| `401` | Missing or invalid bearer token |
| `404` | Product not found |

### `DELETE /api/products/{product_id}`

Deletes a product.

Authentication: required.

Response: `204 No Content` with an empty body.

Errors:

| Status | Meaning |
| --- | --- |
| `401` | Missing or invalid bearer token |
| `404` | Product not found |

## Product Images

### `POST /api/products/images`

Uploads one product image and stores it in `UPLOAD_DIR`.

Authentication: required.

Request:

```http
Content-Type: multipart/form-data
```

Form field: `image`

Accepted formats are JPEG, PNG, WebP, and GIF. The server derives the safe extension from file bytes and does not trust the client MIME type.

Maximum size: 5 MiB. The server identifies the format from file content, not the filename or client MIME type.

Response: `201 Created`

```json
{
  "image": "/uploads/<generated-uuid>.<extension>"
}
```

Use this response path as the product `image` field.

Errors:

| Status | Meaning |
| --- | --- |
| `401` | Missing or invalid bearer token |
| `413` | File exceeds 5 MiB or request exceeds the upload limit |
| `415` | Content is not a valid JPEG, PNG, WebP, or GIF |
| `422` | `image` multipart field is missing |

## Reviews

### `POST /api/reviews`

Submits a customer review for admin moderation. Submission does not publish the review.

Authentication: not required.

Request:

```json
{
  "name": "Amina",
  "rating": 5,
  "comment": "The flowers were beautiful and arrived on time."
}
```

Response: `201 Created` with the review ID and `pending` status.

### `GET /api/reviews`

Returns approved, non-deleted reviews only. Authentication is not required.

### `GET /api/reviews/admin`

Returns all non-deleted submissions and their moderation status.

Authentication: required.

### `PATCH /api/reviews/{review_id}`

Sets the review status to `approved` or `rejected`. Approved reviews appear in `GET /api/reviews`.

Authentication: required.

Request:

```json
{
  "status": "approved"
}
```

## Inquiries

### `POST /api/inquiries`

Stores the customer and event inquiry before the frontend opens WhatsApp. Phone numbers must be Kenyan mobile numbers and are normalized to `254…` format.

Authentication: not required.

### `GET /api/inquiries/admin`

Returns saved inquiries with customer contact details and current status.

Authentication: required.

### `PATCH /api/inquiries/{inquiry_id}`

Updates status to `new`, `contacted`, or `closed`.

Authentication: required.

## Orders

### `GET /api/orders/delivery-areas`

Returns active delivery areas and configured fees.

Authentication: not required.

### `POST /api/orders`

Stores an order request before WhatsApp confirmation. The server checks current product availability and calculates the subtotal from database prices; client-supplied prices are ignored.

Authentication: not required.

### `GET /api/orders/admin`

Returns saved order requests with customer contacts and item-price snapshots.

Authentication: required.

### `PATCH /api/orders/{order_id}`

Updates status to `new`, `confirmed`, `delivered`, or `cancelled`.

Authentication: required.

## Uploaded Files

### `GET /uploads/<filename>`

Serves an uploaded image directly from `UPLOAD_DIR`.

Authentication: not required.

Example:

```text
https://orchid-api.onrender.com/uploads/8f0f...png
```

## CORS

The API allows the configured `FRONTEND_ORIGIN`; outside production it additionally allows HTTP origins on `localhost` and `127.0.0.1` at any port for local development. Production allows only the configured origin. CORS supports credentials and these methods and headers:

- Methods: `GET`, `POST`, `PUT`, `PATCH`, `DELETE`
- Preflight: `OPTIONS`
- Headers: `Authorization`, `Content-Type`, `X-CSRF-Token`
- Credentials: enabled

Set `FRONTEND_ORIGIN` to the exact public frontend origin, for example `https://orchid.onrender.com`, without a trailing slash. If frontend and API are served by the same Render Web Service, the origin should be that Web Service URL.

## Errors and Caching

Errors use this JSON shape and also include a top-level `detail` string for the current frontend client:

```json
{
  "error": {
    "code": "unauthorized",
    "message": "Sign in required.",
    "details": []
  },
  "detail": "Sign in required."
}
```

Error codes are `validation_error`, `unauthorized`, `not_found`, `conflict`, `rate_limited`, `payload_too_large`, `unsupported_media_type`, and `server_error`. Validation errors include field-level entries in `details`. Unhandled server errors return a generic message without a stack trace. Auth responses and admin writes use `Cache-Control: no-store`; public product GET may use `Cache-Control: public, max-age=60`.

## Local cURL Examples

```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/products

curl -X POST http://localhost:8000/api/auth/login \
  -H 'Content-Type: application/json' \
  -c /tmp/orchid-cookies.txt -b /tmp/orchid-cookies.txt \
  -d '{"email":"admin@example.com","password":"your-password"}'

curl -X POST http://localhost:8000/api/products/images \
  -b /tmp/orchid-cookies.txt \
  -H 'X-CSRF-Token: <csrf_token-from-login-response>' \
  -F 'image=@/absolute/path/to/image.jpg'

curl -X POST http://localhost:8000/api/products \
  -b /tmp/orchid-cookies.txt \
  -H 'X-CSRF-Token: <csrf_token-from-login-response>' \
  -H 'Content-Type: application/json' \
  -d '{"id":"sample-bouquet","name":"Sample Bouquet","category":"bouquet","price":4000,"image":"/uploads/example.jpg","description":"A sample bouquet.","includes":null}'
```
