import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.database import SessionLocal
from app.models.catalogue import PackageItem, Product
from app.models.identity import RevokedToken


def test_foreign_keys_are_enforced():
    with SessionLocal() as db:
        db.add(RevokedToken(admin_id=999999, jti="missing-admin", expires_at=__import__("datetime").datetime.now(__import__("datetime").UTC)))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()


def test_slug_can_be_reused_after_soft_delete():
    with SessionLocal() as db:
        first = Product(slug="reuse-me", kind="bouquet", name="Reusable Bouquet", description="A reusable test bouquet.", base_price_kes=100, status="published")
        db.add(first)
        db.flush()
        first.deleted_at = __import__("datetime").datetime.now(__import__("datetime").UTC)
        db.commit()
        second = Product(slug="reuse-me", kind="bouquet", name="Reuse Again", description="A second reusable bouquet.", base_price_kes=200, status="published")
        db.add(second)
        db.commit()
        db.delete(second)
        db.commit()


def test_package_items_limit_is_enforced():
    with SessionLocal() as db:
        product = Product(slug="twelve-item-package", kind="package", name="Twelve Item Package", description="A package with a limit.", base_price_kes=100, status="published")
        db.add(product)
        db.flush()
        for index in range(12):
            db.add(PackageItem(product_id=product.id, item_name=f"Item {index}", quantity=1, sort_order=index))
        db.commit()

        db.add(PackageItem(product_id=product.id, item_name="Item 13", quantity=1, sort_order=12))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()


def test_primary_key_update_is_forbidden():
    with SessionLocal() as db:
        product = Product(slug="immutable-id", kind="bouquet", name="Immutable Product", description="An immutable id test.", base_price_kes=100, status="published")
        db.add(product)
        db.commit()
        with pytest.raises(IntegrityError):
            db.execute(__import__("sqlalchemy").text("UPDATE products SET id = id + 1000 WHERE id = :id"), {"id": product.id})
            db.commit()
        db.rollback()
