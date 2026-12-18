"""Phase 7: migrate legacy products in one transaction."""

import hashlib
import json
import logging
import struct
from pathlib import Path

from alembic import op
from sqlalchemy import inspect, text

revision = "20261218_0007"
down_revision = "20261217_0006"


def image_dimensions(path: Path):
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if data.startswith(b"\xff\xd8"):
        offset = 2
        while offset + 9 < len(data):
            if data[offset] != 0xff:
                offset += 1
                continue
            marker = data[offset + 1]
            length = int.from_bytes(data[offset + 2:offset + 4], "big")
            if marker in (0xc0, 0xc1, 0xc2, 0xc3, 0xc5, 0xc6, 0xc7, 0xc9, 0xca, 0xcb, 0xcd, 0xce, 0xcf):
                height = int.from_bytes(data[offset + 5:offset + 7], "big")
                width = int.from_bytes(data[offset + 7:offset + 9], "big")
                return width, height
            offset += 2 + length
    return None


def upgrade() -> None:
    bind = op.get_bind()
    if "legacy_products" not in inspect(bind).get_table_names():
        return
    rows = bind.execute(text("SELECT id, name, category, price, image, description, includes, created_at FROM legacy_products")).mappings()
    ignored_bouquet_includes = []
    import os
    upload_root = Path(os.getenv("UPLOAD_DIR", "uploads")).resolve()

    for row in rows:
        slug = row["id"]
        if bind.execute(text("SELECT id FROM products WHERE slug = :slug"), {"slug": slug}).first():
            continue
        result = bind.execute(text("""
            INSERT INTO products (slug, kind, name, description, base_price_kes, status, is_sold_out, is_featured, sort_order, published_at)
            VALUES (:slug, :kind, :name, :description, :price, 'published', false, false, 0, :published_at)
        """), {"slug": slug, "kind": row["category"], "name": row["name"], "description": row["description"], "price": row["price"], "published_at": row["created_at"]})
        product_id = result.inserted_primary_key[0] if result.inserted_primary_key else bind.execute(text("SELECT id FROM products WHERE slug = :slug"), {"slug": slug}).scalar_one()

        image_path = str(row["image"] or "")
        candidate = upload_root / image_path.removeprefix("/uploads/") if image_path.startswith("/uploads/") else Path(image_path)
        dimensions = image_dimensions(candidate)
        if dimensions:
            width, height = dimensions
            try:
                data = candidate.read_bytes()
            except OSError:
                data = b""
            checksum = hashlib.sha256(data).hexdigest()
            suffix = candidate.suffix.lower()
            mime = "image/jpeg" if suffix in (".jpg", ".jpeg") else "image/png" if suffix == ".png" else "image/webp" if suffix == ".webp" else "image/gif"
            asset = bind.execute(text("""
                INSERT INTO media_assets (storage_provider, storage_key, checksum_sha256, mime_type, size_bytes, width, height, alt_text, origin)
                VALUES ('local', :storage_key, :checksum, :mime, :size_bytes, :width, :height, :alt_text, 'admin')
            """), {"storage_key": image_path, "checksum": checksum, "mime": mime, "size_bytes": len(data), "width": width, "height": height, "alt_text": row["name"]})
            media_asset_id = asset.inserted_primary_key[0] if asset.inserted_primary_key else bind.execute(text("SELECT id FROM media_assets WHERE storage_key = :key"), {"key": image_path}).scalar_one()
            bind.execute(text("INSERT INTO product_images (product_id, media_asset_id, sort_order) VALUES (:product_id, :media_asset_id, 0)"), {"product_id": product_id, "media_asset_id": media_asset_id})

        includes = row["includes"]
        if isinstance(includes, str):
            try:
                includes = json.loads(includes)
            except json.JSONDecodeError:
                includes = None
        if row["category"] == "bouquet" and isinstance(includes, list) and includes:
            ignored_bouquet_includes.append(slug)
            logging.warning("Legacy bouquet %s has non-empty includes; those values were not migrated.", slug)
        elif row["category"] == "package" and isinstance(includes, list):
            for sort_order, item in enumerate(includes[:12]):
                if isinstance(item, str):
                    bind.execute(text("INSERT INTO package_items (product_id, item_name, quantity, sort_order) VALUES (:product_id, :item, 1, :sort_order)"), {"product_id": product_id, "item": item, "sort_order": sort_order})

    if ignored_bouquet_includes:
        report_path = Path(__file__).resolve().parents[2] / "migration_report_0007.txt"
        report_path.write_text(
            "Legacy bouquet rows with non-empty includes (not migrated):\n"
            + "\n".join(ignored_bouquet_includes)
            + "\n",
            encoding="utf-8",
        )


def downgrade() -> None:
    bind = op.get_bind()
    if "legacy_products" in inspect(bind).get_table_names():
        bind.execute(text("DELETE FROM product_images"))
        bind.execute(text("DELETE FROM package_items"))
        bind.execute(text("DELETE FROM products"))
