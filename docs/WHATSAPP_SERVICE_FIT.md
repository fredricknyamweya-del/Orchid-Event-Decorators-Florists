# Reawap and WhatsApp Fit Audit

**Scope:** Read-only project audit at 2026-12-26. Vendor claims below are **vendor claims** from the supplied marketing description, not independently verified.

## 1. Inventory of WhatsApp-related project surfaces

| Path:line | What it does | Trigger | Classification |
|---|---|---|---|
| [frontend/src/data/business.js](frontend/src/data/business.js#L1) | Default WhatsApp number is `254726794785` (digits only); do not print extended phone details. | App startup/build | Working code |
| [frontend/src/data/business.js](frontend/src/data/business.js#L29) | WhatsApp number comes from `VITE_WHATSAPP_NUMBER` or the default. | App startup/build | Working code |
| [frontend/src/data/business.js](frontend/src/data/business.js#L72) | `createWhatsAppMessage` prefixes every generated message with `Hi Orchid Event Planners, `. | Customer browser action | Working code |
| [frontend/src/utils/whatsapp.js](frontend/src/utils/whatsapp.js#L3) | Builds `https://wa.me/<digits>?text=<encoded>`; rejects missing number or empty message. | Customer browser action | Working code |
| [frontend/.env](frontend/.env#L2) | Sets `VITE_WHATSAPP_NUMBER`; note that line exposes only the configured identifier. | Build configuration | Working config |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#L114) | Documents `VITE_WHATSAPP_NUMBER` as the frontend WhatsApp number. | Deployment setup | Documentation |
| [frontend/src/components/layout/Header.jsx](frontend/src/components/layout/Header.jsx#L75) | Header WhatsApp link uses the general “get in touch” template. | Customer click | Working code |
| [frontend/src/components/layout/MobileMenu.jsx](frontend/src/components/layout/MobileMenu.jsx#L48) | Mobile navigation WhatsApp link uses the Header-provided URL. | Customer click | Working code |
| [frontend/src/components/layout/StickyMobileBar.jsx](frontend/src/components/layout/StickyMobileBar.jsx#L13) | Sticky bar builds the general “get in touch” WhatsApp URL. | Customer click | Working code |
| [frontend/src/components/sections/Contact.jsx](frontend/src/components/sections/Contact.jsx#L5) | Contact section builds a general “get in touch” WhatsApp URL. | Customer click | Working code |
| [frontend/src/components/sections/Contact.jsx](frontend/src/components/sections/Contact.jsx#L104) | Studio-directions template asks about visiting, directions and opening hours. | Customer click | Working code |
| [frontend/src/components/shop/ProductCard.jsx](frontend/src/components/shop/ProductCard.jsx#L11) | Product-order template placeholders: `{product.name}`, `{formatCurrency(product.price)}`, and delivery area blank. | Customer click | Working code |
| [frontend/src/pages/FlowerPage.jsx](frontend/src/pages/FlowerPage.jsx#L39) | Flower detail order template repeats product name, price and a blank delivery area. | Customer click | Working code |
| [frontend/src/pages/ServicePage.jsx](frontend/src/pages/ServicePage.jsx#L17) | Service template placeholder: `{service}`. | Customer click | Working code |
| [frontend/src/components/forms/InquiryForm.jsx](frontend/src/components/forms/InquiryForm.jsx#L101) | Inquiry template fields: name, phone/WhatsApp, email, occasion, date, budget, venue/area, colours/flowers and details. | Customer submit, then browser WhatsApp handoff | Working code |
| [frontend/src/components/forms/InquiryForm.jsx](frontend/src/components/forms/InquiryForm.jsx#L136) | Saves inquiry first, then builds and opens the WhatsApp URL. | Customer submit | Working code |
| [frontend/src/components/shop/CartDrawer.jsx](frontend/src/components/shop/CartDrawer.jsx#L92) | Cart-confirmation template uses saved order public reference plus customer, item, subtotal, delivery and card fields. | Customer submit, then browser WhatsApp handoff | Working code |
| [frontend/src/components/forms/ReviewForm.jsx](frontend/src/components/forms/ReviewForm.jsx#L39) | Review template fields: name, rating and review. | Customer submit, then browser WhatsApp handoff | Working code |
| [frontend/src/components/sections/DeliverySelect.jsx](frontend/src/components/sections/DeliverySelect.jsx#L29) | “Fee confirmed on WhatsApp” is the fallback delivery-payment text. | Customer view/selection | Working code |
| [frontend/src/components/shop/DeliverySelect.jsx](frontend/src/components/shop/DeliverySelect.jsx#L29) | Delivery fee copy says it is confirmed on WhatsApp. | Customer view/selection | Working code |
| [frontend/src/pages/admin/RequestsPage.jsx](frontend/src/pages/admin/RequestsPage.jsx#L155) | Admin footer states WhatsApp confirmation is a separate step. | Admin UI view | Working code |
| [backend/app/models/business.py](backend/app/models/business.py#L29) | Business phone table has canonical 12-digit Kenyan phone and WhatsApp flag. | Nothing; schema only | Working schema |
| [backend/app/utils/phone.py](backend/app/utils/phone.py#L4) | Normalises Kenyan `254…`, `0…` and 9-digit values; rejects other shapes. | Backend inquiry/order validation | Working code |
| [backend/app/routers/inquiries.py](backend/app/routers/inquiries.py#L46) | Inquiry phone validation normalises to `254…` and stores customer/inquiry data. | Customer API submit | Working code |
| [backend/app/routers/orders.py](backend/app/routers/orders.py#L35) | Order phone validation normalises to `254…` and stores customer/order data. | Customer API submit | Working code |
| [backend/app/models/customers.py](backend/app/models/customers.py#L14) | Stores customer name, phone and email. | Backend/API | Working schema |
| [backend/app/models/customers.py](backend/app/models/customers.py#L16) | Stores `marketing_opt_in` and `consent_at`; a constraint requires consent time when opted in. | Backend/API | Working schema |
| [backend/app/models/customers.py](backend/app/models/customers.py#L45) | Inquiry has assignment, status and close fields. | Admin/backend | Working schema |
| [backend/app/models/customers.py](backend/app/models/customers.py#L64) | Inquiry notes are schema-backed. | Nothing currently exposes CRUD | Working schema |
| [backend/app/routers/inquiries.py](backend/app/routers/inquiries.py#L103) | Admin can list inquiries. | Admin action | Working code |
| [backend/app/routers/inquiries.py](backend/app/routers/inquiries.py#L123) | Admin can change inquiry status. | Admin action | Working code |
| [frontend/src/pages/admin/RequestsPage.jsx](frontend/src/pages/admin/RequestsPage.jsx#L1) | Admin request UI supports inquiry/order status transitions. | Admin action | Working code |
| [backend/app/routers/orders.py](backend/app/routers/orders.py#L207) | Admin can list saved orders. | Admin action | Working code |
| [backend/app/routers/orders.py](backend/app/routers/orders.py#L226) | Admin can change order status. | Admin action | Working code |
| [backend/app/models/orders.py](backend/app/models/orders.py#L66) | Analytics tracks WhatsApp order/inquiry/call/directions click event types. | Frontend would trigger; no router call located in audit | Schema working, integration UNCLEAR |
| [backend/app/models/notifications.py](backend/app/models/notifications.py#L10) | Notification outbox supports `email`/`whatsapp`, recipient, body, status and retry fields. | Nothing currently creates or processes rows found | Working schema only; no worker |
| [backend/alembic/versions/20261217_0005_orders_notifications.py](backend/alembic/versions/20261217_0005_orders_notifications.py#L10) | Migration creates the outbox table. | Deployment migration | Working migration |
| [backend/app/main.py](backend/app/main.py#L135) | Purge CLI deletes sent outbox rows older than 30 days. | Admin/operator CLI | Working retention code |
| [backend/app/main.py](backend/app/main.py#L152) | Anonymise CLI deletes customer identifying fields and anonymises closed inquiries after 730 days. | Admin/operator CLI | Working retention code |
| [backend/app/main.py](backend/app/main.py#L691) | Registered blueprints contain auth, inquiries, orders, products and reviews; no WhatsApp webhook blueprint. | App startup | Working code / NOT FOUND for webhook |
| [backend/requirements.txt](backend/requirements.txt#L24) | HTTP and notification dependencies include `httpx` and `aiosmtplib`. | Nothing yet; package availability | Package declaration |
| [backend/Pipfile](backend/Pipfile#L16) | `httpx` is declared. | Nothing yet | Package declaration |
| [backend/Pipfile](backend/Pipfile#L19) | `aiosmtplib` is declared for SMTP. | Nothing yet | Package declaration |
| [.env.example](.env.example#L1) | General app/database/admin/secrets/media env template; no WhatsApp provider key or webhook secret. | Deployment setup | Working config template |
| [backend/app/core/config.py](backend/app/core/config.py#L7) | Loads environment values for database/admin/secrets/media, no provider settings. | App startup | Working code |
| [backend/app/core/security.py](backend/app/core/security.py#L70) | Mutating admin routes require CSRF double-token comparison. | Admin browser action | Working code |
| [backend/app/core/rate_limit.py](backend/app/core/rate_limit.py#L19) | Login is limited to five attempts per IP per minute. | Public login request | Working code |
| [backend/app/main.py](backend/app/main.py#L254) | CORS allows configured frontend origin and localhost in development. | Browser/API request | Working code |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#L69) | Render uses one Gunicorn web worker; no outbox worker or cron is documented. | Deployment | Documentation |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#L77) | Deployment environment variables include database/admin/CORS/media settings; no WhatsApp settings. | Deployment setup | Documentation |
| [docs/CONNECTING.md](docs/CONNECTING.md#L3) | Says inquiry, review and order actions remain WhatsApp links and backend has no endpoints for them. | Documentation | Documentation |
| [docs/API.md](docs/API.md#L300) | Inquiry API stores customer/event inquiry before the frontend opens WhatsApp. | Customer API submit | Documentation |
| [docs/API.md](docs/API.md#L326) | Order API stores order and price facts before WhatsApp confirmation. | Customer API submit | Documentation |
| [docs/ERD.md](docs/ERD.md#L58) | ERD links inquiries and orders as potential outbox owners. | Documentation/schema | Documentation |
| [docs/FRONTEND_AUDIT.md](docs/FRONTEND_AUDIT.md#L319) | Documents exact WhatsApp/order flow and templates. | Documentation | Documentation |

## 2. Capability matrix

| Capability | Status | Evidence | How it works today | Vendor adoption |
|---|---|---|---|---|
| Link an existing WhatsApp number via QR/pairing | **NOT PRESENT** | [frontend/src/utils/whatsapp.js](frontend/src/utils/whatsapp.js#L3), [frontend/src/data/business.js](frontend/src/data/business.js#L29) | wa.me opens the configured number in WhatsApp; no number-linking service is implemented. | **vendor claim**: QR/pairing is vendor-specific and would be UNRELATED to current wa.me links unless backend sending replaces handoffs. |
| REST API sends text/image/video/voice/document/location | **NOT PRESENT** as a provider integration; text-only browser handoffs | [frontend/src/utils/whatsapp.js](frontend/src/utils/whatsapp.js#L3), [backend/app/models/notifications.py](backend/app/models/notifications.py#L10) | The browser sends text through wa.me. Outbox schema can hold text; no API client or media types. | **vendor claim**: could EXTEND outbound automation; not present today. |
| Signed HMAC webhooks for replies/delivery | **NOT PRESENT** | [backend/app/main.py](backend/app/main.py#L691) | No webhook blueprint or signature check found. | **vendor claim**: could EXTEND inbound automation and delivery tracking. |
| Per-message queued/sent/delivered/read/failed | **PARTIAL** | [backend/app/models/notifications.py](backend/app/models/notifications.py#L10) | Outbox has pending/sending/sent/failed and sent-at, but no queued/delivery/read states or provider updates. | Vendor could EXTEND it; read/transport states would need model/provider mapping. |
| Number-on-WhatsApp check | **NOT PRESENT** | [backend/app/utils/phone.py](backend/app/utils/phone.py#L4) | Kenyan format is validated only; no registration lookup. | **vendor claim**: could EXTEND before sending. |
| Bulk campaigns and opt-out controls | **NOT PRESENT**; opt-in schema partial | [backend/app/models/customers.py](backend/app/models/customers.py#L16) | `marketing_opt_in` and `consent_at` exist, but no CSV, scheduler, STOP processing or campaign UI. | Vendor could EXTEND/partially DUPLICATE consent storage. |
| OTP and alerts | **NOT PRESENT** | [backend/app/core/security.py](backend/app/core/security.py#L1), [backend/app/core/rate_limit.py](backend/app/core/rate_limit.py#L19) | Admin login uses password plus session/CSRF; no OTP or TOTP. | **vendor claim**: would EXTEND OTP/alert needs; not a duplicate. |
| Order/delivery updates | **PLANNED IN DOCS ONLY / NOT BUILT** | [frontend/src/pages/admin/RequestsPage.jsx](frontend/src/pages/admin/RequestsPage.jsx#L155), [backend/app/models/notifications.py](backend/app/models/notifications.py#L10) | Status fields exist and confirmation remains manual on WhatsApp. | Vendor could EXTEND this gap; backend admin status is local storage, not an outbound sender. |
| Appointment reminders | **NOT PRESENT** | [backend/app/models/customers.py](backend/app/models/customers.py#L35) | Inquiry event date exists, but no reminder scheduler or sending service. | **vendor claim**: could EXTEND for event follow-ups. |
| Shared team inbox | **PARTIAL** | [backend/app/routers/inquiries.py](backend/app/routers/inquiries.py#L103), [frontend/src/pages/admin/RequestsPage.jsx](frontend/src/pages/admin/RequestsPage.jsx#L88) | A database inquiry list and status actions exist for admins, but no agent chat/replies/inbound inbox. | Vendor could REPLACE browser/chat inbox only if inbound replies are used; status list is separate. |
| Chatbots/AI assistants through webhooks | **NOT PRESENT** | [backend/app/main.py](backend/app/main.py#L691) | No chatbot or webhook route. | **vendor claim**: could EXTEND, but project has no chatbot plan. |
| Groups and member management | **NOT PRESENT** | NOT FOUND | No group model or route found. | **vendor claim**: UNCLEAR/unrelated to customer ordering goals. |
| n8n/Make/HTTP automation | **NOT PRESENT** | [backend/requirements.txt](backend/requirements.txt#L24), [backend/app/models/notifications.py](backend/app/models/notifications.py#L10) | HTTP library exists, but no automation integration or outbound calls. | Vendor could EXTEND via no-code or HTTP. |
| Several numbers/team roles | **PARTIAL** | [backend/app/models/business.py](backend/app/models/business.py#L29), [backend/app/models/identity.py](backend/app/models/identity.py#L13) | Business phone schema and admin role field exist, but no multiple-number routing or team UI. | **vendor claim**: DUPLICATE team account concept only; project roles/phone routing are incomplete. |
| Per-number pricing, M-Pesa/card | **NOT PRESENT** | [README.md](README.md#L3), [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#L77) | Project explicitly has no in-app card or M-Pesa payment flow. | **vendor claim**: vendor billing only; project would remain on separate payment confirmation. |
| Spam restriction warning | **UNRELATED / RISK** | [backend/app/models/business.py](backend/app/models/business.py#L29) | Project stores a business WhatsApp number but has no safety/warm-up control. | **vendor claim**: vendor cannot be treated as guarantee; adoption creates this external risk. |

### Customer WhatsApp templates

- General: `Hi Orchid Event Planners, I'd like to get in touch.` ([frontend/src/data/business.js](frontend/src/data/business.js#L72), [frontend/src/components/layout/Header.jsx](frontend/src/components/layout/Header.jsx#L75)). Number: `VITE_WHATSAPP_NUMBER` or default from [frontend/src/data/business.js](frontend/src/data/business.js#L29).
- Studio visit: `I'd like to visit your studio. Could you confirm directions and opening hours?` ([frontend/src/components/sections/Contact.jsx](frontend/src/components/sections/Contact.jsx#L104)).
- Product order: `I'd like to order: {product.name} ({price}). Delivery area: ____ .` ([frontend/src/components/shop/ProductCard.jsx](frontend/src/components/shop/ProductCard.jsx#L11)).
- Flower detail: same product-name, price and blank-delivery-area placeholders ([frontend/src/pages/FlowerPage.jsx](frontend/src/pages/FlowerPage.jsx#L39)).
- Service inquiry: `I'd like to plan {service}.` ([frontend/src/pages/ServicePage.jsx](frontend/src/pages/ServicePage.jsx#L17)).
- Inquiry: name, phone/WhatsApp, email, occasion, date, budget, venue/area, colours/flowers and details ([frontend/src/components/forms/InquiryForm.jsx](frontend/src/components/forms/InquiryForm.jsx#L101)).
- Cart: saved public reference, items, subtotal, delivery area/fee, customer name/phone and optional card message ([frontend/src/components/shop/CartDrawer.jsx](frontend/src/components/shop/CartDrawer.jsx#L92)).
- Review: name, rating and review ([frontend/src/components/forms/ReviewForm.jsx](frontend/src/components/forms/ReviewForm.jsx#L39)).

## 3. Overlap and redundancy analysis

- **wa.me browser handoffs vs vendor outbound API:** real overlap for general text and single-user/customer-triggered sends. Existing effort is concentrated in [frontend/src/utils/whatsapp.js](frontend/src/utils/whatsapp.js#L3), [frontend/src/data/business.js](frontend/src/data/business.js#L72) and each template call site. Adoption could simplify direct text handoffs, but the project would still need the public route and business-number configuration unless it removes all links.
- **Outbox schema vs vendor delivery/outbox service:** real partial overlap. The project already spent schema effort on channels, recipient, body, attempts and status in [backend/app/models/notifications.py](backend/app/models/notifications.py#L10). Adopting vendor sending could make provider-provider retry fields either duplicated or remapped, but no worker exists now, so vendor could replace the project's planned sender/worker rather than a working implementation.
- **Admin request inbox vs vendor shared inbox:** partial overlap only. Database/admin status work is in [backend/app/routers/inquiries.py](backend/app/routers/inquiries.py#L103), [backend/app/routers/orders.py](backend/app/routers/orders.py#L207) and [frontend/src/pages/admin/RequestsPage.jsx](frontend/src/pages/admin/RequestsPage.jsx#L88). It could complement a vendor inbox for internal records, but would not be deleted unless inbound conversational handling replaces the database workflow.
- **Phone consent fields vs vendor opt-in records:** partial overlap. The project stores marketing consent in [backend/app/models/customers.py](backend/app/models/customers.py#L16); this is real work a vendor adoption could sync or reconcile, not fully replace by adoption alone. No unsubscribe implementation exists.
- **NO overlap for inbound replies, media, number checks, bulk campaign scheduler, delivery receipts, groups or chatbot.**

## 4. Gaps vendor could fill

- **New-inquiry/admin alert:** add outbox creation after successful inquiry commit in [backend/app/routers/inquiries.py](backend/app/routers/inquiries.py#L82). Vendor integration plug-in point: a notification service called after commit.
- **New-order/admin alert:** add outbox creation after successful order commit in [backend/app/routers/orders.py](backend/app/routers/orders.py#L101). Integration plug-in: post-commit notification sender/service.
- **Customer confirmation:** create a confirmation send in the same post-commit order/inquiry paths; templates could use [backend/app/models/orders.py](backend/app/models/orders.py#L10) public reference and customer fields.
- **Delivery update:** map `confirmed`/`delivered` transitions in [backend/app/routers/orders.py](backend/app/routers/orders.py#L226) to outbound notifications.
- **Event follow-up/reminder:** use inquiry `event_date` in [backend/app/models/customers.py](backend/app/models/customers.py#L35) and a scheduled worker; no current scheduler hook exists.
- **Inbound replies/shared inbox:** add a public webhook blueprint and message model under [backend/app/main.py](backend/app/main.py#L691), and expose links/threads in [frontend/src/pages/admin/RequestsPage.jsx](frontend/src/pages/admin/RequestsPage.jsx#L88).
- **Delivery status updates:** add provider receipt handling to a webhook route, updating [backend/app/models/notifications.py](backend/app/models/notifications.py#L10).
- **STOP/consent and campaign controls:** extend [backend/app/models/customers.py](backend/app/models/customers.py#L16) and add webhook/admin endpoints; no campaign UI exists.

## 5. Risks and constraints

- **Personal data leaving project:** customer full name, phone and email live in [backend/app/models/customers.py](backend/app/models/customers.py#L14); inquiry details/preferences/venue/date live in [backend/app/models/customers.py](backend/app/models/customers.py#L45); order address/card message/public reference/status/items live in [backend/app/models/orders.py](backend/app/models/orders.py#L10). Notification recipient/body may hold these in [backend/app/models/notifications.py](backend/app/models/notifications.py#L10).
- **Retention/anonymisation:** sent outbox rows are purged after 30 days by [backend/app/main.py](backend/app/main.py#L135); closed-inquiry fields become `Anonymised` and customer identifiers are removed after 730 days by [backend/app/main.py](backend/app/main.py#L152). Marketing consent is constrained in [backend/app/models/customers.py](backend/app/models/customers.py#L23).
- **Secrets:** no WhatsApp API key or webhook secret exists. Existing secret handling uses `.env`, long `SECRET_KEY`, and host secret manager guidance in [.env.example](.env.example#L1), [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#L77), [docs/IMAGE_STORAGE.md](docs/IMAGE_STORAGE.md#L30). A provider API key and HMAC secret would need backend-only env variables and must not be sent to Vite; no names are defined in project evidence.
- **Webhook endpoint:** no route is registered, as shown by [backend/app/main.py](backend/app/main.py#L691). CORS in [backend/app/main.py](backend/app/main.py#L254) is browser-origin-specific and does not itself secure provider webhooks. A webhook needs raw-body HMAC verification, provider allow-list/secret handling, replay protection and dedicated rate limiting; [backend/app/core/security.py](backend/app/core/security.py#L70) applies CSRF to admin mutations, not webhook authenticity, and [backend/app/core/rate_limit.py](backend/app/core/rate_limit.py#L19) is login-only.
- **Official-platform assumptions:** NOT FOUND. The project assumes a wa.me/open-WhatsApp customer handoff, not Meta template approval; no Twilio, Meta Graph API or WhatsApp template provider is cited. [docs/CONNECTING.md](docs/CONNECTING.md#L3) explicitly describes frontend-only WhatsApp handoff.
- **Deployment:** Render starts one Gunicorn worker with no worker/cron configured in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#L69). Outbox processing, campaigns and webhooks would need an explicit worker/cron or durable external automation. Cold starts/spin-down are noted in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#L251).
- **Database:** POST form write paths and notification outbox need PostgreSQL in production, as documented in [docs/DATABASE.md](docs/DATABASE.md#L3). Migrations must run before deployment [docs/DATABASE.md](docs/DATABASE.md#L53), while outbox processing must be added separately.

## 6. Summary table

| Capability | Project status | Overlap | Priority | Suggested decision |
|---|---|---|---|---|
| Existing-number linking | NOT PRESENT | No overlap in backend | MEDIUM | Later, verify vendor connection model |
| REST media/text sending | PARTIAL text handoffs only | Direct overlap for text; no API sender | HIGH | Adopt only for backend-initiated sends |
| HMAC/reply/delivery webhooks | NOT PRESENT | None | MEDIUM | Later |
| Delivery/read tracking | PARTIAL status storage only | Outbox schema overlap | HIGH | Later |
| Number-on-WhatsApp check | NOT PRESENT | None | MEDIUM | Later |
| Campaign/bulk/STOP | NOT PRESENT | Partial consent overlap | LOW for current sales flow | Not needed now |
| OTP/alerts | NOT PRESENT | None | MEDIUM | Later |
| Order/delivery updates | NOT BUILT | Status/outbox partial overlap | HIGH | Adopt after owner confirmation |
| Reminders | NOT PRESENT | Inquiry date as future input | MEDIUM | Later |
| Shared team inbox | PARTIAL database request inbox | Partial overlap | MEDIUM | Later; do not replace admin records prematurely |
| Chatbots/AI | NOT PRESENT | None | LOW | Not needed now |
| Groups | NOT PRESENT | None | LOW | Not needed now |
| n8n/Make/HTTP automation | NOT PRESENT | Potential outbox HTTP overlap | MEDIUM | Later |
| Several numbers/team roles | PARTIAL | Role and phone schema partial | LOW | Later |
| Vendor billing/M-Pesa/card | NOT PRESENT | Different from project payments | LOW | Not needed; payment remains external |

## 7. Owner/vendor questions

1. Does Reawap use the official WhatsApp Business Platform or an existing-number linked-device connection?
2. Is **QR/pairing code** connection support verified for the exact Reawap plan offered, and how many linked-device slots does it consume?
3. What happens to the business number if WhatsApp restricts or bans it for spam or policy reasons?
4. Is the vendor warning about restriction and ban risk included in its terms, and does it provide recovery or replacement-number guidance?
5. Where are customer names, phone numbers, message bodies, media and delivery events stored and processed?
6. What are the data-processing, retention, deletion, export and anonymisation terms?
7. Which regions/subprocessors may receive customer data?
8. How are REST API keys and webhook HMAC secrets issued, rotated and revoked?
9. What exact signed payload, signature header and replay format does the webhook use?
10. What inbound reply events and delivery/read statuses are actually delivered, and at what latency?
11. Does number validation guarantee WhatsApp registration and can it be used repeatedly without additional cost/rate limits?
12. Are CSV fields, timezone scheduling, STOP handling, pacing, daily caps and warm-up included on the quoted per-number price?
13. Are outbound templates subject to approval, and can text/media be sent without template approval under the chosen connection model?
14. Can it send to Kenya numbers only or all formats, and how are opt-in and STOP handled for Kenyan recipients?
15. Does the per-number fee include unlimited messages or are volume/provider fees separate?
16. Are M-Pesa and card billing separate from delivery payments, and can the vendor provide Kenyan VAT/receipting details?
17. Is Reawap available for multi-agent access, separate roles and multiple numbers on one account?

## Determination limits

- **NOT FOUND:** no Reawap integration, provider API client, webhook route, inbound message table, campaign implementation or message-template approval configuration.
- **UNCLEAR:** whether any undocumented frontend analytics call posts WhatsApp click events, because the analytics model exists but no located call site was found; whether vendor services map to official or linked-device WhatsApp because vendor answers are not in the project; whether a future worker exists because there is no deployment or service evidence for it.
- **Files read: 34 unique source/config/doc files** in this audit.
- **Saved report:** `docs/WHATSAPP_SERVICE_FIT.md`

## 8. Project-owned implementation update

- Added durable notification outbox metadata and provider-neutral delivery states in [backend/app/models/notifications.py](backend/app/models/notifications.py#L10).
- Added consent and unsubscribe timestamps in [backend/app/models/customers.py](backend/app/models/customers.py#L16).
- Added notification REST, retry, status and webhook routes in [backend/app/routers/notifications.py](backend/app/routers/notifications.py#L1).
- HMAC webhook verification uses `NOTIFICATION_WEBHOOK_SECRET` from [backend/app/core/config.py](backend/app/core/config.py#L7) when configured.
- Inquiry and order submissions now enqueue durable WhatsApp-channel notifications in [backend/app/routers/inquiries.py](backend/app/routers/inquiries.py#L82) and [backend/app/routers/orders.py](backend/app/routers/orders.py#L101).
- Inquiry status transitions, order status transitions and STOP/consent endpoints are now backed by database state.
- Inquiry notes, assignment fields and one-click customer reply links are available through [backend/app/routers/inquiries.py](backend/app/routers/inquiries.py#L123) and [frontend/src/pages/admin/RequestsPage.jsx](frontend/src/pages/admin/RequestsPage.jsx#L88).
- Marketing opt-in controls now exist in [frontend/src/components/forms/InquiryForm.jsx](frontend/src/components/forms/InquiryForm.jsx#L1) and [frontend/src/components/shop/CartDrawer.jsx](frontend/src/components/shop/CartDrawer.jsx#L35).
- The remaining exact Reawap boundary is actual account linking and WhatsApp transport. This project can prepare, queue, retry and track messages, but it cannot truthfully mark a message as sent or link a WhatsApp number without an external transport/official API or a separately provisioned automation client.
