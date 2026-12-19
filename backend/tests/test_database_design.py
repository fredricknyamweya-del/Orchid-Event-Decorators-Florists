import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.database import SessionLocal
from app.models.catalogue import PackageItem, Product
from app.core.database import Base
from app.models.identity import RevokedToken


def test_product_persistence_round_trip_and_serialization():
    with SessionLocal() as db:
        product = Product(
            slug="serialized-persistence",
            kind="bouquet",
            name="Serialized Bouquet",
            description="A persisted and serialized bouquet.",
            base_price_kes=2750,
            status="published",
        )
        db.add(product)
        db.commit()

    with SessionLocal() as db:
        persisted = db.scalar(select(Product).where(Product.slug == "serialized-persistence"))
        assert persisted is not None
        assert persisted.name == "Serialized Bouquet"
        assert persisted.base_price_kes == 2750

        payload = persisted.to_dict()
        assert payload["slug"] == "serialized-persistence"
        assert payload["base_price_kes"] == 2750
        assert persisted.serialize() == payload
        assert payload["created_at"] is None or isinstance(payload["created_at"], str)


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


def test_published_at_is_set_when_published():
    with SessionLocal() as db:
        product = Product(slug="published-listener", kind="bouquet", name="Published Listener", description="A published listener test.", base_price_kes=100, status="published", published_at=None)
        db.add(product)
        db.commit()
        assert product.published_at is not None


def test_constraint_and_index_names_are_valid():
    from sqlalchemy import CheckConstraint, Index
    names = set()
    for table in Base.metadata.tables.values():
        for constraint in table.constraints:
            if constraint.name:
                assert len(constraint.name) <= 63
                assert not constraint.name.startswith(f"ck_{table.name}_ck_")
                assert constraint.name not in names
                names.add(constraint.name)
        for index in table.indexes:
            if isinstance(index, Index):
                assert len(index.name) <= 63
                assert not index.name.startswith(f"ix_{table.name}_ix_")
                assert index.name not in names
                names.add(index.name)


def test_primary_key_update_is_forbidden():
    with SessionLocal() as db:
        product = Product(slug="immutable-id", kind="bouquet", name="Immutable Product", description="An immutable id test.", base_price_kes=100, status="published")
        db.add(product)
        db.commit()
        with pytest.raises(IntegrityError):
            db.execute(__import__("sqlalchemy").text("UPDATE products SET id = id + 1000 WHERE id = :id"), {"id": product.id})
            db.commit()
        db.rollback()
