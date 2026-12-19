import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.models.identity import Admin
from app.models.business import BusinessProfile, OpeningHour, DeliveryArea
from app.models.catalogue import Product
from sqlalchemy.exc import OperationalError


def seed():
    try:
        with SessionLocal() as db:
            owner_email = os.getenv("ADMIN_EMAIL")
            owner_hash = os.getenv("ADMIN_PASSWORD_HASH")
            if owner_email and owner_hash:
                owner = db.query(Admin).filter(Admin.email == owner_email).first()
                if owner is None:
                    db.add(Admin(email=owner_email, password_hash=owner_hash, full_name="Orchid Owner", role="owner", is_active=True))

            if db.get(BusinessProfile, 1) is None:
                db.add(BusinessProfile(id=1, business_name="Orchid Event Decorators & Florists", timezone="Africa/Nairobi"))

            for weekday in range(7):
                if db.query(OpeningHour).filter_by(weekday=weekday, business_profile_id=1).first() is None:
                    db.add(OpeningHour(business_profile_id=1, weekday=weekday, opens_at=None, closes_at=None, is_closed=weekday == 6))

            for name, fee, sort_order in (
                ("Nairobi CBD", 500, 1),
                ("Westlands", 800, 2),
                ("Kilimani", None, 3),
                ("Lavington", None, 4),
                ("Kileleshwa", None, 5),
                ("Karen", 1200, 6),
                ("Runda", None, 7),
                ("Other Nairobi area", None, 8),
            ):
                if db.query(DeliveryArea).filter(DeliveryArea.name == name).first() is None:
                    db.add(DeliveryArea(name=name, fee_kes=fee, is_active=True, sort_order=sort_order))

            samples = (
                ("classic-red-roses", "Classic Red Roses", "bouquet", 4500),
                ("pink-romance-bouquet", "Pink Romance Bouquet", "bouquet", 5200),
                ("sunshine-bouquet", "Sunshine Bouquet", "bouquet", 3800),
                ("orchid-deluxe-package", "Orchid Deluxe Package", "package", 8500),
                ("celebration-package", "Celebration Package", "package", 9800),
                ("birthday-surprise-package", "Birthday Surprise Package", "package", 6500),
                ("wedding-table-package", "Wedding Table Package", "package", 15000),
                ("anniversary-luxury-package", "Anniversary Luxury Package", "package", 12000),
            )
            for slug, name, kind, price in samples:
                if db.query(Product).filter(Product.slug == slug).first() is None:
                    db.add(Product(slug=slug, kind=kind, name=name, description=f"Beautiful {name.lower()} for your occasion.", base_price_kes=price, status="published", is_sold_out=False, is_featured=False, sort_order=0))
            db.commit()
    except OperationalError as error:
        if "no such table" in str(error).lower() or "undefinedtable" in str(error).lower():
            print("Database is not migrated. Run: alembic upgrade head")
            raise SystemExit(0)
        raise


if __name__ == "__main__":
    seed()
