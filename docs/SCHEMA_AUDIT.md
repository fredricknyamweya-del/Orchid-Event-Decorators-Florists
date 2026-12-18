# Orchid Schema Audit

## Scope

This audit compares the 40 SQLAlchemy/Alembic design tables against Section 3 of `docs/database-design.md`. The workspace design file is currently a 23-line placeholder rather than the 1,174-line restored document; table and rule comparisons therefore use the complete specification supplied in the implementation conversation. Restore and compare the real workspace file before launch.

## Summary

| Phase | Done | Partial | Missing |
| --- | ---: | ---: | ---: |
| Before fixes | 36 | 4 | 0 |
| After fixes | 39 | 1 | 0 |

The four initial partial items were product/service slug database validation, `public_ref` generation, the deferrable product-image order constraint, and name/length naming invariants. The naming and reference fixes are complete; SQLite still cannot express deferrable constraints.

## Table checklist

| Table | Context | Status | Audit note |
| --- | --- | --- | --- |
| admins | Identity and access | Done | Email, password, name, role, activity and login timestamp covered. |
| revoked_tokens | Identity and access | Done | Append-only, optional SET NULL admin FK, unique jti, expiry index. |
| login_attempts | Identity and access | Done | Append-only, email/ip pseudonym fields and composite indexes. |
| audit_log | Identity and access | Done | Optional SET NULL actor, snapshot email, action check, JSON changes, trace indexes. |
| media_assets | Media | Done | Provider, key/checksum, MIME, size, dimensions, alt, origin, soft delete and partial indexes. |
| media_variants | Media | Done | Cascade FK, kind, key, dimensions, size and unique asset/kind. |
| occasions | Catalogue | Done | Slug format trigger/check, name, sort order and active flag. |
| flowers | Catalogue | Done | CITEXT name, length check and uniqueness. |
| products | Catalogue | Done | Slug, kind, text, price, status, flags, publication, soft delete and partial indexes. |
| product_variants | Catalogue | Done | Cascade, label, price, default/active flags, soft delete and partial unique indexes. |
| product_images | Catalogue | Partial | Composite PK and order uniqueness covered; DEFERRABLE INITIALLY DEFERRED is PostgreSQL-only. SQLite service-level reordering is required. |
| product_occasions | Catalogue | Done | Composite PK and filter index; cascade/restrict delete rules covered. |
| product_flowers | Catalogue | Done | Composite PK, nullable stem check and filter index covered. |
| package_items | Catalogue | Done | Package-kind and 12-item triggers on insert/update, item and sort checks. |
| product_price_history | Catalogue | Done | Append-only price trigger log and cascade/set-null/restrict FKs covered. |
| site_sections | Site content | Done | Section key, text checks, media/admin optional SET NULL FKs. |
| services | Site content | Done | Slug trigger/partial uniqueness, text checks, media SET NULL, soft delete and public index. |
| clients | Site content | Done | CITEXT name, logo SET NULL, visibility, sort and soft-delete partial uniqueness. |
| portfolio_items | Site content | Done | Text, optional service/occasion FKs, visibility, sort and soft delete. |
| portfolio_item_media | Site content | Done | Composite PK, display order and cascade/restrict FKs. |
| faqs | Site content | Done | Optional service CASCADE, question/answer checks, publication and soft delete. |
| business_profile | Business profile | Done | Singleton, public text, coordinates, maps URL, cutoff, timezone and announcement. |
| business_phones | Business profile | Done | Singleton child, label, canonical phone check, WhatsApp and sort order. |
| opening_hours | Business profile | Done | Singleton child, weekday, time/closed check and profile-day uniqueness. |
| business_closures | Business profile | Done | Singleton child, unique closure date and reason length. |
| social_links | Business profile | Done | Platform enum/check, HTTPS URL, platform uniqueness and sort order. |
| delivery_areas | Business profile | Done | CITEXT name, nullable fee, activity and sort order. |
| seo_meta | SEO | Done | Exactly-one-owner check, text checks, unique owner partial indexes and SET NULL image. |
| redirects | SEO | Done | From/to paths, 301/302/308 status and unique source. |
| customers | Customers and enquiries | Done | Personal fields, canonical phone, marketing consent and anonymised timestamp. |
| budget_bands | Customers and enquiries | Done | Unique label, range checks and active ordering. |
| inquiries | Customers and enquiries | Done | Mandatory customer, optional lookup/admin FKs, lifecycle, closure check and indexes. |
| inquiry_notes | Customers and enquiries | Done | Cascade inquiry, optional SET NULL admin, note length and timeline index. |
| inquiry_media | Customers and enquiries | Done | Cascade inquiry, restrict media, and customer-origin trigger. |
| reviews | Reviews | Done | Optional lookups, display/rating/comment/status/source checks and public indexes. |
| review_replies | Reviews | Done | Unique review FK and one-reply cardinality, optional admin, reply text check. |
| order_requests | Order log and analytics | Done | Public reference generation, snapshot fields, status, delivery and lookup FKs. |
| order_request_items | Order log and analytics | Done | Cascade order, restrict product, optional variant, snapshots and quantity check. |
| analytics_events | Order log and analytics | Done | Append-only event type, path and session hash fields with indexes. |
| notification_outbox | Notifications | Done | Channel/status/attempt checks, at-most-one-owner check and due partial index. |

## Final verification

- Fresh SQLite `upgrade head`: succeeded.
- SQLite `downgrade base`: succeeded.
- SQLite `upgrade head` after downgrade: succeeded.
- Design tables: exactly 40, excluding `alembic_version`, `legacy_products`, and the SQLite-only `order_ref_counter` support table.
- SQLite support tables: 1 (`order_ref_counter`).
- Constraint/index naming test: passed.
- Full SQLite pytest suite: 28 passed, 0 failed.
- Migration report `backend/migration_report_0007.txt`: not produced because no qualifying legacy bouquet includes were present in the migration fixture/run.

## Required rules verified

- Slugs use lower-case regex/database triggers and reserve `images`.
- Product publication sets `published_at` through a before-insert/before-update listener.
- Package items require `kind = 'package'` and are limited to 12; SQLite and PostgreSQL triggers cover insert/update paths.
- Inquiry media requires customer origin.
- Notification outbox allows at most one of `inquiry_id` and `order_request_id`.
- Foreign keys use `ON UPDATE NO ACTION`; delete rules are implemented in SQLAlchemy metadata and migrations.
- Public reviews remain pending until approved and review replies have a unique review FK.

## Deviations

1. `docs/database-design.md` in the workspace is a 23-line placeholder. It must be replaced by the real 1,174-line document before the audit is considered source-complete.
2. SQLite cannot express `DEFERRABLE INITIALLY DEFERRED`; PostgreSQL migration adds the deferrable constraint, while SQLite reordering must be transactionally ordered at service level.
3. PostgreSQL execution is not available in this workspace session, so PostgreSQL trigger and role behavior remains pending runtime verification.
4. `order_ref_counter` is an additional SQLite-only portability table excluded from the 40-table design count.
