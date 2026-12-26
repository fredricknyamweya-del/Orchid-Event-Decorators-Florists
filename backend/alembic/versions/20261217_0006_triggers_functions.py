"""Phase 6: database triggers and sequence/counter support."""

from alembic import op

revision = "20261217_0006"
down_revision = "20261217_0005"

UPDATED_TABLES = (
    "admins","media_assets","media_variants","occasions","flowers","products","product_variants",
    "package_items","site_sections","services","clients","portfolio_items","faqs","business_profile","business_phones",
    "opening_hours","business_closures","social_links","delivery_areas","seo_meta","redirects","customers",
    "budget_bands","inquiries","inquiry_notes","reviews","review_replies","order_requests","order_request_items",
    "notification_outbox",
)


def upgrade() -> None:
    bind = op.get_bind()
    dialect = bind.dialect.name

    if dialect == "postgresql":
        op.execute("CREATE EXTENSION IF NOT EXISTS citext")
        op.execute("CREATE SEQUENCE IF NOT EXISTS order_ref_seq")
        op.execute("ALTER TABLE product_images ADD CONSTRAINT uq_product_images_order UNIQUE (product_id, sort_order) DEFERRABLE INITIALLY DEFERRED")
        op.execute("""
        CREATE OR REPLACE FUNCTION set_updated_at() RETURNS trigger AS $$
        BEGIN NEW.updated_at = now(); RETURN NEW; END;
        $$ LANGUAGE plpgsql;
        """)
        op.execute("""
        CREATE OR REPLACE FUNCTION forbid_id_update() RETURNS trigger AS $$
        BEGIN IF NEW.id IS DISTINCT FROM OLD.id THEN RAISE EXCEPTION 'primary key update is forbidden'; END IF; RETURN NEW; END;
        $$ LANGUAGE plpgsql;
        """)
        op.execute("""
        CREATE OR REPLACE FUNCTION package_items_check() RETURNS trigger AS $$
        DECLARE kind text; count_items integer;
        BEGIN SELECT p.kind INTO kind FROM products p WHERE p.id = NEW.product_id;
        IF kind IS DISTINCT FROM 'package' THEN RAISE EXCEPTION 'package_items require a package'; END IF;
        IF TG_OP = 'INSERT' OR (TG_OP = 'UPDATE' AND NEW.product_id IS DISTINCT FROM OLD.product_id) THEN
          SELECT count(*) INTO count_items FROM package_items WHERE product_id = NEW.product_id;
          IF count_items >= 12 THEN RAISE EXCEPTION 'package has more than 12 items'; END IF;
        END IF;
        RETURN NEW; END;
        $$ LANGUAGE plpgsql;
        """)
        op.execute("""
        CREATE OR REPLACE FUNCTION inquiry_media_check() RETURNS trigger AS $$
        BEGIN IF NOT EXISTS (SELECT 1 FROM media_assets m WHERE m.id = NEW.media_asset_id AND m.origin = 'customer') THEN RAISE EXCEPTION 'inquiry media must be customer-origin'; END IF; RETURN NEW; END;
        $$ LANGUAGE plpgsql;
        """)
        op.execute("""
        CREATE OR REPLACE FUNCTION price_history_check() RETURNS trigger AS $$
        BEGIN IF TG_TABLE_NAME = 'products' THEN IF NEW.base_price_kes IS DISTINCT FROM OLD.base_price_kes THEN INSERT INTO product_price_history(product_id, variant_id, old_price_kes, new_price_kes, changed_by_admin_id) VALUES (NEW.id, NULL, OLD.base_price_kes, NEW.base_price_kes, NULL); END IF;
        ELSE IF NEW.price_kes IS DISTINCT FROM OLD.price_kes THEN INSERT INTO product_price_history(product_id, variant_id, old_price_kes, new_price_kes, changed_by_admin_id) VALUES (NEW.product_id, NEW.id, OLD.price_kes, NEW.price_kes, NULL); END IF; END IF; RETURN NEW; END;
        $$ LANGUAGE plpgsql;
        """)
        for table in UPDATED_TABLES:
            op.execute(f"DROP TRIGGER IF EXISTS tr_{table}_updated_at ON {table}")
            op.execute(f"CREATE TRIGGER tr_{table}_updated_at BEFORE UPDATE ON {table} FOR EACH ROW EXECUTE FUNCTION set_updated_at()")
            op.execute(f"DROP TRIGGER IF EXISTS tr_{table}_forbid_id ON {table}")
            op.execute(f"CREATE TRIGGER tr_{table}_forbid_id BEFORE UPDATE OF id ON {table} FOR EACH ROW EXECUTE FUNCTION forbid_id_update()")
        op.execute("CREATE TRIGGER tr_products_price_history AFTER UPDATE OF base_price_kes ON products FOR EACH ROW EXECUTE FUNCTION price_history_check()")
        op.execute("CREATE TRIGGER tr_variants_price_history AFTER UPDATE OF price_kes ON product_variants FOR EACH ROW EXECUTE FUNCTION price_history_check()")
        op.execute("CREATE TRIGGER tr_package_items_check BEFORE INSERT OR UPDATE ON package_items FOR EACH ROW EXECUTE FUNCTION package_items_check()")
        op.execute("CREATE TRIGGER tr_inquiry_media_check BEFORE INSERT ON inquiry_media FOR EACH ROW EXECUTE FUNCTION inquiry_media_check()")
        op.execute("CREATE OR REPLACE FUNCTION next_order_ref() RETURNS text AS $$ DECLARE n bigint; BEGIN n := nextval('order_ref_seq'); RETURN 'OR-' || to_char(extract(year from now())::int, 'FM0000') || '-' || lpad(n::text, 6, '0'); END; $$ LANGUAGE plpgsql")
        op.execute("ALTER TABLE order_requests ALTER COLUMN public_ref SET DEFAULT next_order_ref()")
        op.execute("""
        CREATE OR REPLACE FUNCTION validate_slug() RETURNS trigger AS $$
        BEGIN
          IF NEW.slug IS NULL OR NEW.slug = 'images' OR NEW.slug !~ '^[a-z0-9]+(-[a-z0-9]+)*$' THEN
            RAISE EXCEPTION 'invalid slug';
          END IF;
          RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """)
        op.execute("CREATE TRIGGER tr_products_slug BEFORE INSERT OR UPDATE OF slug ON products FOR EACH ROW EXECUTE FUNCTION validate_slug()")
        op.execute("CREATE TRIGGER tr_services_slug BEFORE INSERT OR UPDATE OF slug ON services FOR EACH ROW EXECUTE FUNCTION validate_slug()")
        op.execute("CREATE TRIGGER tr_occasions_slug BEFORE INSERT OR UPDATE OF slug ON occasions FOR EACH ROW EXECUTE FUNCTION validate_slug()")
    else:
        op.execute("CREATE TABLE IF NOT EXISTS order_ref_counter (id integer PRIMARY KEY CHECK (id = 1), last_number integer NOT NULL DEFAULT 0)")
        op.execute("INSERT OR IGNORE INTO order_ref_counter(id, last_number) VALUES (1, 0)")
        for table in UPDATED_TABLES:
            op.execute(f"CREATE TRIGGER IF NOT EXISTS tr_{table}_updated_at AFTER UPDATE ON {table} BEGIN UPDATE {table} SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id; END")
            op.execute(f"CREATE TRIGGER IF NOT EXISTS tr_{table}_forbid_id BEFORE UPDATE OF id ON {table} BEGIN SELECT RAISE(ABORT, 'primary key update is forbidden'); END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_products_price_history AFTER UPDATE OF base_price_kes ON products BEGIN INSERT INTO product_price_history(product_id, old_price_kes, new_price_kes, created_at) SELECT NEW.id, OLD.base_price_kes, NEW.base_price_kes, CURRENT_TIMESTAMP WHERE OLD.base_price_kes IS NOT NEW.base_price_kes; END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_variants_price_history AFTER UPDATE OF price_kes ON product_variants BEGIN INSERT INTO product_price_history(product_id, variant_id, old_price_kes, new_price_kes, created_at) SELECT NEW.product_id, NEW.id, OLD.price_kes, NEW.price_kes, CURRENT_TIMESTAMP WHERE OLD.price_kes IS NOT NEW.price_kes; END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_package_items_kind_insert BEFORE INSERT ON package_items WHEN (SELECT kind FROM products WHERE id = NEW.product_id) IS NOT 'package' BEGIN SELECT RAISE(ABORT, 'package_items require a package'); END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_package_items_kind_update BEFORE UPDATE OF product_id ON package_items WHEN (SELECT kind FROM products WHERE id = NEW.product_id) IS NOT 'package' BEGIN SELECT RAISE(ABORT, 'package_items require a package'); END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_package_items_limit_insert BEFORE INSERT ON package_items WHEN (SELECT count(*) FROM package_items WHERE product_id = NEW.product_id) >= 12 BEGIN SELECT RAISE(ABORT, 'package has more than 12 items'); END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_package_items_limit_update BEFORE UPDATE OF product_id ON package_items WHEN NEW.product_id <> OLD.product_id AND (SELECT count(*) FROM package_items WHERE product_id = NEW.product_id) >= 12 BEGIN SELECT RAISE(ABORT, 'package has more than 12 items'); END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_inquiry_media_origin BEFORE INSERT ON inquiry_media WHEN (SELECT origin FROM media_assets WHERE id = NEW.media_asset_id) IS NOT 'customer' BEGIN SELECT RAISE(ABORT, 'inquiry media must be customer-origin'); END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_products_slug_insert BEFORE INSERT ON products WHEN NEW.slug IS NULL OR NEW.slug = 'images' OR NEW.slug GLOB '*[^a-z0-9-]*' OR NEW.slug NOT GLOB '[a-z0-9]*' OR NEW.slug GLOB '*-' OR NEW.slug GLOB '-*' OR NEW.slug GLOB '*--*' BEGIN SELECT RAISE(ABORT, 'invalid slug'); END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_products_slug_update BEFORE UPDATE OF slug ON products WHEN NEW.slug IS NULL OR NEW.slug = 'images' OR NEW.slug GLOB '*[^a-z0-9-]*' OR NEW.slug NOT GLOB '[a-z0-9]*' OR NEW.slug GLOB '*-' OR NEW.slug GLOB '-*' OR NEW.slug GLOB '*--*' BEGIN SELECT RAISE(ABORT, 'invalid slug'); END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_services_slug_insert BEFORE INSERT ON services WHEN NEW.slug IS NULL OR NEW.slug = 'images' OR NEW.slug GLOB '*[^a-z0-9-]*' OR NEW.slug NOT GLOB '[a-z0-9]*' OR NEW.slug GLOB '*-' OR NEW.slug GLOB '-*' OR NEW.slug GLOB '*--*' BEGIN SELECT RAISE(ABORT, 'invalid slug'); END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_services_slug_update BEFORE UPDATE OF slug ON services WHEN NEW.slug IS NULL OR NEW.slug = 'images' OR NEW.slug GLOB '*[^a-z0-9-]*' OR NEW.slug NOT GLOB '[a-z0-9]*' OR NEW.slug GLOB '*-' OR NEW.slug GLOB '-*' OR NEW.slug GLOB '*--*' BEGIN SELECT RAISE(ABORT, 'invalid slug'); END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_occasions_slug_insert BEFORE INSERT ON occasions WHEN NEW.slug IS NULL OR NEW.slug GLOB '*[^a-z0-9-]*' OR NEW.slug NOT GLOB '[a-z0-9]*' OR NEW.slug GLOB '*-' OR NEW.slug GLOB '-*' OR NEW.slug GLOB '*--*' BEGIN SELECT RAISE(ABORT, 'invalid slug'); END")
        op.execute("CREATE TRIGGER IF NOT EXISTS tr_occasions_slug_update BEFORE UPDATE OF slug ON occasions WHEN NEW.slug IS NULL OR NEW.slug GLOB '*[^a-z0-9-]*' OR NEW.slug NOT GLOB '[a-z0-9]*' OR NEW.slug GLOB '*-' OR NEW.slug GLOB '-*' OR NEW.slug GLOB '*--*' BEGIN SELECT RAISE(ABORT, 'invalid slug'); END")


def downgrade() -> None:
    bind = op.get_bind()
    dialect = bind.dialect.name
    if dialect == "postgresql":
        op.execute("ALTER TABLE product_images DROP CONSTRAINT IF EXISTS uq_product_images_order")
        for table in UPDATED_TABLES:
            op.execute(f"DROP TRIGGER IF EXISTS tr_{table}_updated_at ON {table}")
            op.execute(f"DROP TRIGGER IF EXISTS tr_{table}_forbid_id ON {table}")
        op.execute("DROP TRIGGER IF EXISTS tr_products_price_history ON products")
        op.execute("DROP TRIGGER IF EXISTS tr_variants_price_history ON product_variants")
        op.execute("DROP TRIGGER IF EXISTS tr_package_items_check ON package_items")
        op.execute("DROP TRIGGER IF EXISTS tr_inquiry_media_check ON inquiry_media")
        op.execute("DROP TRIGGER IF EXISTS tr_products_slug ON products")
        op.execute("DROP TRIGGER IF EXISTS tr_services_slug ON services")
        op.execute("DROP TRIGGER IF EXISTS tr_occasions_slug ON occasions")
        op.execute("DROP FUNCTION IF EXISTS validate_slug() CASCADE")
        op.execute("DROP FUNCTION IF EXISTS set_updated_at() CASCADE")
        op.execute("DROP FUNCTION IF EXISTS forbid_id_update() CASCADE")
        op.execute("DROP FUNCTION IF EXISTS package_items_check() CASCADE")
        op.execute("DROP FUNCTION IF EXISTS inquiry_media_check() CASCADE")
        op.execute("DROP FUNCTION IF EXISTS price_history_check() CASCADE")
        op.execute("DROP FUNCTION IF EXISTS next_order_ref() CASCADE")
        op.execute("DROP SEQUENCE IF EXISTS order_ref_seq")
    else:
        for table in UPDATED_TABLES:
            op.execute(f"DROP TRIGGER IF EXISTS tr_{table}_updated_at")
            op.execute(f"DROP TRIGGER IF EXISTS tr_{table}_forbid_id")
        for name in ("tr_products_price_history","tr_variants_price_history","tr_package_items_kind_insert","tr_package_items_kind_update","tr_package_items_limit_insert","tr_package_items_limit_update","tr_inquiry_media_origin","tr_products_slug_insert","tr_products_slug_update","tr_services_slug_insert","tr_services_slug_update","tr_occasions_slug_insert","tr_occasions_slug_update"):
            op.execute(f"DROP TRIGGER IF EXISTS {name}")
        op.execute("DROP TABLE IF EXISTS order_ref_counter")
