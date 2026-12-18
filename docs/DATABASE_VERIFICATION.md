# Database Verification Checklist

The implementation is based on the supplied Orchid Production Database Design. `docs/database-design.md` must contain the complete 1174-line source document before this checklist can be marked against the real Section 3 specification.

## Context totals

| Context | Tables | Status |
| --- | ---: | --- |
| Identity and access | 4 | Done |
| Media | 2 | Done |
| Catalogue | 9 | Done |
| Site content | 6 | Done |
| Business profile | 6 | Done |
| SEO | 2 | Done |
| Customers and enquiries | 5 | Done |
| Reviews | 2 | Done |
| Order log and analytics | 3 | Done |
| Notifications | 1 | Done |
| **Total** | **40** | **Partial: source verification required** |

## Tables

| Table | Context | Status | Notes |
| --- | --- | --- | --- |
| admins | Identity | Done | One owner/editor admin model |
| revoked_tokens | Identity | Done | Append-only retention target |
| login_attempts | Identity | Done | Append-only retention target |
| audit_log | Identity | Done | JSON payload, no updated_at |
| media_assets | Media | Done | Soft delete and partial indexes |
| media_variants | Media | Done | Cascade from media_assets |
| occasions | Catalogue | Partial | Slug/lowercase trigger needs PostgreSQL verification |
| flowers | Catalogue | Done | CITEXT name |
| products | Catalogue | Done | Slug, kind, status, soft delete, partial indexes |
| product_variants | Catalogue | Done | Soft delete and default partial uniqueness |
| product_images | Catalogue | Done | Composite primary key and display order |
| product_occasions | Catalogue | Done | Composite join |
| product_flowers | Catalogue | Done | Stem count and composite join |
| package_items | Catalogue | Done | Package-kind trigger and 12-item trigger |
| product_price_history | Catalogue | Done | Append-only price trigger |
| site_sections | Site content | Done | Unique section key |
| services | Site content | Done | Slug soft-delete uniqueness |
| clients | Site content | Done | CITEXT name and soft delete |
| portfolio_items | Site content | Done | Service/occasion optional references |
| portfolio_item_media | Site content | Done | Composite join |
| faqs | Site content | Done | Optional service and soft delete |
| business_profile | Business | Done | Singleton id check |
| business_phones | Business | Done | Canonical phone check and order |
| opening_hours | Business | Done | Weekday and opening-time checks |
| business_closures | Business | Done | Unique closure date |
| social_links | Business | Done | Platform and platform uniqueness |
| delivery_areas | Business | Done | CITEXT name and null fee support |
| seo_meta | SEO | Done | Exactly one owner check and partial owner indexes |
| redirects | SEO | Done | From/to path and status checks |
| customers | Customers | Done | Canonical phone and anonymisation fields |
| budget_bands | Customers | Done | Active lookup and range checks |
| inquiries | Customers | Done | Lifecycle and optional owner references |
| inquiry_notes | Customers | Done | Admin and inquiry references |
| inquiry_media | Customers | Done | Customer-origin trigger |
| reviews | Reviews | Done | Pending-by-default, approval and soft delete |
| review_replies | Reviews | Done | Unique review reply |
| order_requests | Orders | Done | Snapshot fields and public reference |
| order_request_items | Orders | Done | Snapshot fields and line uniqueness |
| analytics_events | Orders | Done | Append-only event fields |
| notification_outbox | Notifications | Done | At-most-one owner check and due partial index |

## Required database rules

- Product/service slug format and `images` reservation: partially enforced in models; PostgreSQL regex and SQLite trigger parity require migration verification.
- Package parent kind and 12-item limit: implemented in migration triggers.
- Inquiry media customer-origin: implemented in migration triggers.
- Notification outbox at most one owner: implemented with boolean arithmetic.
- `forbid_id_update`, `set_updated_at`, and price history: implemented in migration triggers.
- Public review visibility and one reply: model constraints and service filtering required.
- Customer phone lookup: service normalisation pending final verification.
