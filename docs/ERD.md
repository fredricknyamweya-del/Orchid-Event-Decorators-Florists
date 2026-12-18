# Orchid Database ERD

```mermaid
erDiagram
    admins |o--o{ audit_log : performed_by
    admins |o--o{ revoked_tokens : revoked_for
    admins |o--o{ media_assets : uploads
    media_assets ||--o{ media_variants : has_variants
    products ||--o{ product_variants : sold_as
    products ||--o{ package_items : includes
    products ||--o{ product_price_history : price_log
    product_variants |o--o{ product_price_history : variant_log
    admins |o--o{ product_price_history : changed_by
    products ||--o{ product_images : gallery
    media_assets ||--o{ product_images : used_by
    products ||--o{ product_occasions : tagged
    occasions ||--o{ product_occasions : groups
    products ||--o{ product_flowers : contains
    flowers ||--o{ product_flowers : used_in
    media_assets |o--o{ site_sections : image_of
    media_assets |o--o{ services : image_of
    media_assets |o--o{ clients : logo_of
    admins |o--o{ site_sections : edited_by
    services |o--o{ portfolio_items : shown_by
    occasions |o--o{ portfolio_items : event_type
    portfolio_items ||--|{ portfolio_item_media : pictured_by
    media_assets ||--o{ portfolio_item_media : used_by
    services |o--o{ faqs : answers
    business_profile ||--o{ business_phones : has
    business_profile ||--o{ opening_hours : opens
    business_profile ||--o{ business_closures : closed_on
    business_profile ||--o{ social_links : links
    products ||--o| seo_meta : seo_of
    services ||--o| seo_meta : seo_of
    site_sections ||--o| seo_meta : seo_of
    media_assets |o--o{ seo_meta : share_image
    customers ||--o{ inquiries : submits
    occasions |o--o{ inquiries : for_occasion
    services |o--o{ inquiries : about_service
    budget_bands |o--o{ inquiries : budget
    admins |o--o{ inquiries : assigned
    inquiries ||--o{ inquiry_notes : has_notes
    admins |o--o{ inquiry_notes : writes
    inquiries ||--o{ inquiry_media : has_references
    media_assets ||--o{ inquiry_media : used_by
    customers |o--o{ reviews : writes
    products |o--o{ reviews : reviewed
    occasions |o--o{ reviews : about
    admins |o--o{ reviews : moderates
    reviews ||--o| review_replies : answered_by
    admins |o--o{ review_replies : writes
    customers |o--o{ order_requests : places
    delivery_areas ||--o{ order_requests : delivered_to
    order_requests ||--|{ order_request_items : contains
    products ||--o{ order_request_items : ordered_as
    product_variants |o--o{ order_request_items : size_chosen
    products |o--o{ analytics_events : clicked
    inquiries |o--o{ notification_outbox : triggers
    order_requests |o--o{ notification_outbox : triggers

    admins { bigint id PK citext email UK text password_hash text full_name text role bool is_active timestamptz last_login_at }
    revoked_tokens { bigint id PK bigint admin_id FK text jti UK timestamptz expires_at }
    login_attempts { bigint id PK citext email text ip_hash bool succeeded }
    audit_log { bigint id PK bigint actor_admin_id FK citext actor_email text action text entity_type bigint entity_id jsonb changes }
    media_assets { bigint id PK text storage_provider text storage_key UK text mime_type int width int height text origin }
    media_variants { bigint id PK bigint media_asset_id FK text kind text storage_key int width int height }
    occasions { bigint id PK text slug UK text name int sort_order bool is_active }
    flowers { bigint id PK citext name UK }
    products { bigint id PK text slug UK text kind text name int base_price_kes text status bool is_featured }
    product_variants { bigint id PK bigint product_id FK text label int price_kes bool is_default }
    product_images { bigint product_id PK,FK bigint media_asset_id PK,FK int sort_order }
    product_occasions { bigint product_id PK,FK bigint occasion_id PK,FK }
    product_flowers { bigint product_id PK,FK bigint flower_id PK,FK int stem_count }
    package_items { bigint id PK bigint product_id FK text item_name int quantity int sort_order }
    product_price_history { bigint id PK bigint product_id FK bigint variant_id FK int old_price_kes int new_price_kes }
    site_sections { bigint id PK text section_key UK bigint media_asset_id FK bigint updated_by_admin_id FK }
    services { bigint id PK text slug UK text title text summary bigint media_asset_id FK }
    clients { bigint id PK citext name UK bigint logo_media_asset_id FK }
    portfolio_items { bigint id PK text title bigint service_id FK bigint occasion_id FK }
    portfolio_item_media { bigint portfolio_item_id PK,FK bigint media_asset_id PK,FK int sort_order }
    faqs { bigint id PK bigint service_id FK text question text answer }
    business_profile { smallint id PK text business_name citext email numeric latitude numeric longitude }
    business_phones { bigint id PK smallint business_profile_id FK text phone UK }
    opening_hours { bigint id PK smallint business_profile_id FK smallint weekday time opens_at time closes_at }
    business_closures { bigint id PK smallint business_profile_id FK date closed_on text reason }
    social_links { bigint id PK smallint business_profile_id FK text platform text url }
    delivery_areas { bigint id PK citext name UK int fee_kes bool is_active }
    seo_meta { bigint id PK bigint product_id FK bigint service_id FK bigint site_section_id FK text canonical_path }
    redirects { bigint id PK text from_path UK text to_path smallint status_code }
    customers { bigint id PK text full_name text phone UK citext email timestamptz anonymized_at }
    budget_bands { bigint id PK text label UK int min_kes int max_kes }
    inquiries { bigint id PK bigint customer_id FK bigint occasion_id FK bigint service_id FK text status }
    inquiry_notes { bigint id PK bigint inquiry_id FK bigint admin_id FK text note }
    inquiry_media { bigint inquiry_id PK,FK bigint media_asset_id PK,FK }
    reviews { bigint id PK bigint customer_id FK bigint product_id FK text display_name smallint rating text status }
    review_replies { bigint id PK bigint review_id FK,UK bigint admin_id FK text reply }
    order_requests { bigint id PK text public_ref UK bigint customer_id FK bigint delivery_area_id FK int subtotal_kes bool same_day }
    order_request_items { bigint id PK bigint order_request_id FK bigint product_id FK bigint variant_id FK int unit_price_kes smallint quantity }
    analytics_events { bigint id PK bigint product_id FK text event_type text page_path text session_hash }
    notification_outbox { bigint id PK text channel text recipient text status timestamptz sent_at }
```
