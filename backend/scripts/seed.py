import ast
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.models.product import Product


PRODUCTS_SOURCE = (
    Path(__file__).resolve().parents[2]
    / "frontend"
    / "src"
    / "data"
    / "products.js"
)


def load_products() -> list[dict]:
    try:
        source = PRODUCTS_SOURCE.read_text(encoding="utf-8")
        products = []
        for export_name, category in (("bouquets", "bouquet"), ("giftPackages", "package")):
            match = re.search(
                rf"export\s+const\s+{export_name}\s*=\s*(\[.*?\])\s*;",
                source,
                flags=re.DOTALL,
            )
            if not match:
                raise ValueError(f"Could not find exported catalogue '{export_name}'.")

            literal = match.group(1)
            literal = re.sub(r"([{,]\s*)([A-Za-z_$][\w$]*)(\s*:)", r"\1'\2'\3", literal)
            literal = re.sub(r"\bnull\b", "None", literal)
            entries = ast.literal_eval(literal)
            if not isinstance(entries, list) or any(not isinstance(item, dict) for item in entries):
                raise ValueError(f"Catalogue export '{export_name}' is not an array of objects.")
            for entry in entries:
                products.append(
                    {
                        "id": entry["id"],
                        "name": entry["name"],
                        "category": category,
                        "price": entry["price"],
                        "image": entry["image"],
                        "description": entry["description"],
                        "includes": entry.get("includes"),
                    }
                )
        return products
    except (OSError, SyntaxError, ValueError, KeyError) as error:
        raise RuntimeError(f"Could not parse frontend catalogue at {PRODUCTS_SOURCE}: {error}") from error


def seed_products():
    products = load_products()
    with SessionLocal() as db:
        inserted = 0
        for product in products:
            if db.get(Product, product["id"]) is None:
                db.add(Product(**product))
                inserted += 1
        db.commit()
        print(f"Added {inserted} missing products from the frontend catalogue.")


if __name__ == "__main__":
    seed_products()