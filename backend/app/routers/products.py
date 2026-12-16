from pathlib import Path
import re
from uuid import uuid4

from flask import Blueprint, jsonify, request
from sqlalchemy import select

from app.core.config import UPLOAD_DIR
from app.core.database import SessionLocal
from app.models.product import Product
from app.routers.auth import require_admin

products_bp = Blueprint("products", __name__, url_prefix="/api/products")
IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
MAX_IMAGE_BYTES = 5 * 1024 * 1024


def require_admin_request():
    admin = require_admin()
    if isinstance(admin, tuple):
        return None, admin
    return admin, None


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
        return None, "A JSON request body is required."

    id_value = body.get("id")
    name = body.get("name")
    category = body.get("category")
    price = body.get("price")
    image = body.get("image")
    description = body.get("description")
    includes = body.get("includes")

    if not isinstance(id_value, str) or not 2 <= len(id_value) <= 80 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", id_value):
        return None, "Product ID must be a lowercase slug of 2-80 characters."
    if not isinstance(name, str) or not 2 <= len(name) <= 120:
        return None, "Product name must contain 2-120 characters."
    if category not in ("bouquet", "package"):
        return None, "Product category must be 'bouquet' or 'package'."
    if isinstance(price, bool) or not isinstance(price, int) or not 0 <= price <= 10_000_000:
        return None, "Product price must be an integer from 0 through 10000000."
    if not isinstance(image, str) or not 1 <= len(image) <= 500:
        return None, "Product image must contain 1-500 characters."
    if not isinstance(description, str) or not 2 <= len(description) <= 500:
        return None, "Product description must contain 2-500 characters."
    if includes is not None:
        if not isinstance(includes, list) or len(includes) > 12 or any(not isinstance(item, str) for item in includes):
            return None, "Product includes must be an array of up to 12 strings or null."

    return {
        "id": id_value,
        "name": name,
        "category": category,
        "price": price,
        "image": image,
        "description": description,
        "includes": includes,
    }, None


@products_bp.get("")
def list_products():
    with SessionLocal() as db:
        records = db.scalars(select(Product).order_by(Product.category, Product.name)).all()
        return jsonify([product_dict(record) for record in records])


@products_bp.post("/images")
def upload_image():
    _, auth_error = require_admin_request()
    if auth_error:
        return auth_error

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
def create_product():
    _, auth_error = require_admin_request()
    if auth_error:
        return auth_error

    product, error = validate_product(request.get_json(silent=True))
    if error:
        return jsonify(detail=error), 422

    with SessionLocal() as db:
        if db.get(Product, product["id"]):
            return jsonify(detail="A product with this ID already exists."), 409
        record = Product(**product)
        db.add(record)
        db.commit()
        db.refresh(record)
        return jsonify(product_dict(record)), 201


@products_bp.put("/<product_id>")
def update_product(product_id: str):
    _, auth_error = require_admin_request()
    if auth_error:
        return auth_error

    product, error = validate_product(request.get_json(silent=True))
    if error:
        return jsonify(detail=error), 422
    if product_id != product["id"]:
        return jsonify(detail="Product ID cannot be changed."), 400

    with SessionLocal() as db:
        record = db.get(Product, product_id)
        if not record:
            return jsonify(detail="Product not found."), 404
        for key, value in product.items():
            setattr(record, key, value)
        db.commit()
        db.refresh(record)
        return jsonify(product_dict(record))


@products_bp.delete("/<product_id>")
def delete_product(product_id: str):
    _, auth_error = require_admin_request()
    if auth_error:
        return auth_error

    with SessionLocal() as db:
        record = db.get(Product, product_id)
        if not record:
            return jsonify(detail="Product not found."), 404
        db.delete(record)
        db.commit()
        return "", 204