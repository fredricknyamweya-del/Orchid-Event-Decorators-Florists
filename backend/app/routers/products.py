import re
from pathlib import Path
from uuid import uuid4

from flask import Blueprint, jsonify, request, url_for
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.config import UPLOAD_DIR
from app.core.database import SessionLocal
from app.core.security import require_admin
from app.models.product import Product

products_bp = Blueprint("products", __name__, url_prefix="/api/products")
IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
MAX_IMAGE_BYTES = 5 * 1024 * 1024
PRODUCT_FIELDS = {
    "id",
    "name",
    "category",
    "price",
    "image",
    "description",
    "includes",
}


def product_dict(record: Product) -> dict:
    return {
        "id": record.id,
        "name": record.name,
        "category": record.category,
        "price": record.price,
        "image": record.image,
        "description": record.description,
        "includes": record.includes,
    }


def validate_product(body):
    if not isinstance(body, dict):
        return None, [{"field": "body", "message": "A JSON object is required."}]

    errors = []
    for field in sorted(PRODUCT_FIELDS - body.keys()):
        errors.append({"field": field, "message": "This field is required."})
    for field in sorted(body.keys() - PRODUCT_FIELDS):
        errors.append({"field": field, "message": "Unknown field."})

    product = {field: body.get(field) for field in PRODUCT_FIELDS}
    for field in ("id", "name", "category", "image", "description"):
        value = product[field]
        if not isinstance(value, str):
            if field in body:
                errors.append({"field": field, "message": "Must be a string."})
            continue
        product[field] = value.strip()

    product_id = product["id"]
    if isinstance(product_id, str):
        if not 2 <= len(product_id) <= 80 or not re.fullmatch(
            r"[a-z0-9]+(?:-[a-z0-9]+)*", product_id
        ):
            errors.append(
                {"field": "id", "message": "Must be a lowercase slug of 2-80 characters."}
            )
        elif product_id == "images":
            errors.append({"field": "id", "message": "This product ID is reserved."})

    name = product["name"]
    if isinstance(name, str) and not 2 <= len(name) <= 120:
        errors.append({"field": "name", "message": "Must contain 2-120 characters."})

    category = product["category"]
    if isinstance(category, str) and category not in ("bouquet", "package"):
        errors.append({"field": "category", "message": "Must be 'bouquet' or 'package'."})

    price = product["price"]
    if isinstance(price, bool) or not isinstance(price, int) or not 0 <= price <= 10_000_000:
        errors.append(
            {"field": "price", "message": "Must be an integer from 0 through 10000000."}
        )

    image = product["image"]
    if isinstance(image, str) and not 1 <= len(image) <= 500:
        errors.append({"field": "image", "message": "Must contain 1-500 characters."})

    description = product["description"]
    if isinstance(description, str) and not 2 <= len(description) <= 500:
        errors.append(
            {"field": "description", "message": "Must contain 2-500 characters."}
        )

    includes = product["includes"]
    if includes is not None:
        if not isinstance(includes, list):
            errors.append({"field": "includes", "message": "Must be an array or null."})
        elif len(includes) > 12:
            errors.append({"field": "includes", "message": "Must contain at most 12 items."})
        else:
            normalized_includes = []
            for index, item in enumerate(includes):
                if not isinstance(item, str):
                    errors.append(
                        {"field": f"includes[{index}]", "message": "Must be a string."}
                    )
                    continue
                item = item.strip()
                if not item or len(item) > 120:
                    errors.append(
                        {
                            "field": f"includes[{index}]",
                            "message": "Must contain 1-120 non-whitespace characters.",
                        }
                    )
                normalized_includes.append(item)
            product["includes"] = normalized_includes

    if errors:
        return None, errors
    return product, None


def product_validation_error(details):
    message = "Product data failed validation."
    return (
        jsonify(
            error={"code": "validation_error", "message": message, "details": details},
            detail=message,
        ),
        422,
    )


@products_bp.get("")
def list_products():
    with SessionLocal() as db:
        records = db.scalars(select(Product).order_by(Product.created_at, Product.id)).all()
        return jsonify([product_dict(record) for record in records])


@products_bp.post("/images")
@require_admin
def upload_image():
    image = request.files.get("image")
    if image is None:
        return jsonify(detail="An image file is required."), 422

    extension = IMAGE_TYPES.get(image.mimetype)
    if not extension:
        return jsonify(detail="Use a JPEG, PNG, WebP, or GIF image."), 415

    contents = image.read(MAX_IMAGE_BYTES + 1)
    if not contents or len(contents) > MAX_IMAGE_BYTES:
        return jsonify(detail="Images must be smaller than 5 MB."), 413

    directory = Path(UPLOAD_DIR)
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{extension}"
    (directory / filename).write_bytes(contents)
    return jsonify(image=f"/uploads/{filename}")


@products_bp.post("")
@require_admin
def create_product():
    product, errors = validate_product(request.get_json(silent=True))
    if errors:
        return product_validation_error(errors)

    with SessionLocal() as db:
        if db.get(Product, product["id"]):
            return jsonify(detail="A product with this ID already exists."), 409
        record = Product(**product)
        db.add(record)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            return jsonify(detail="A product with this ID already exists."), 409
        db.refresh(record)
        response = jsonify(product_dict(record))
        response.status_code = 201
        response.headers["Location"] = url_for(
            "products.update_product", product_id=record.id
        )
        return response


@products_bp.put("/<product_id>")
@require_admin
def update_product(product_id: str):
    with SessionLocal() as db:
        record = db.get(Product, product_id)
        if not record:
            return jsonify(detail="Product not found."), 404

        product, errors = validate_product(request.get_json(silent=True))
        if errors:
            return product_validation_error(errors)
        if product_id != product["id"]:
            return product_validation_error(
                [{"field": "id", "message": "Product ID cannot be changed."}]
            )

        for key, value in product.items():
            setattr(record, key, value)
        db.commit()
        db.refresh(record)
        return jsonify(product_dict(record))


@products_bp.delete("/<product_id>")
@require_admin
def delete_product(product_id: str):
    with SessionLocal() as db:
        record = db.get(Product, product_id)
        if not record:
            return jsonify(detail="Product not found."), 404
        db.delete(record)
        db.commit()
        return "", 204