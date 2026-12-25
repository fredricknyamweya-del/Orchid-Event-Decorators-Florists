import hashlib
import re
import struct
import zlib
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4
from urllib.parse import urlsplit

from flask import Blueprint, g, jsonify, request, url_for
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.core.config import (
    CDN_BASE_URL,
    MEDIA_STORAGE_PROVIDER,
    MEDIA_UPLOAD_TTL_SECONDS,
    UPLOAD_DIR,
)
from app.core.database import SessionLocal
from app.core.security import require_admin
from app.models.catalogue import Product, PackageItem, ProductImage
from app.models.media import MediaAsset, MediaUpload
from app.services.image_processing import InvalidImage, sanitize_image
from app.services import media_storage

products_bp = Blueprint("products", __name__, url_prefix="/api/products")
MAX_IMAGE_BYTES = 5 * 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PRODUCT_FIELDS = {
    "id",
    "name",
    "category",
    "price",
    "image",
    "description",
    "includes",
}
ALLOWED_IMAGE_MIME_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


def image_asset(db, record: Product) -> MediaAsset | None:
    return db.execute(
        select(MediaAsset)
        .join(ProductImage, ProductImage.media_asset_id == MediaAsset.id)
        .where(ProductImage.product_id == record.id, MediaAsset.deleted_at.is_(None))
        .order_by(ProductImage.sort_order)
        .limit(1)
    ).scalar_one_or_none()


def main_image(db, record: Product) -> str:
    asset = image_asset(db, record)
    return media_storage.public_image_url(asset.storage_key, asset.storage_provider) if asset else ""


def package_names(db, record: Product) -> list[str] | None:
    if record.kind != "package":
        return None
    names = db.scalars(
        select(PackageItem.item_name)
        .where(PackageItem.product_id == record.id)
        .order_by(PackageItem.sort_order)
    ).all()
    return list(names)


def product_dict(db, record: Product) -> dict:
    return {
        "id": record.slug,
        "name": record.name,
        "category": record.kind,
        "price": record.base_price_kes,
        "image": main_image(db, record),
        "description": record.description,
        "includes": package_names(db, record),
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
    elif isinstance(image, str) and not valid_image_reference(image):
        errors.append({"field": "image", "message": "Choose an uploaded image or an application image path."})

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

    if category == "bouquet" and isinstance(product["includes"], list) and product["includes"]:
        errors.append({
            "field": "includes",
            "message": "Bouquets cannot have package items.",
        })

    if errors:
        return None, errors
    return product, None


def valid_image_reference(image: str) -> bool:
    if image.startswith(("/images/", "/uploads/")):
        parsed = urlsplit(image)
        return (
            parsed.path == image
            and not any(segment in {".", ".."} for segment in image.split("/"))
            and "\\" not in image
            and "%" not in image
        )
    if not CDN_BASE_URL:
        return False
    base = urlsplit(CDN_BASE_URL)
    parsed = urlsplit(image)
    return (
        parsed.scheme == "https"
        and parsed.netloc == base.netloc
        and parsed.path.startswith("/products/")
        and not parsed.query
        and not parsed.fragment
        and not any(segment in {".", ".."} for segment in parsed.path.split("/"))
        and "%" not in parsed.path
    )


def product_validation_error(details):
    message = "Product data failed validation."
    return (
        jsonify(
            error={"code": "validation_error", "message": message, "details": details},
            detail=message,
        ),
        422,
    )


def detect_image_extension(contents: bytes) -> str | None:
    if contents.startswith(b"\xff\xd8\xff") and contents.endswith(b"\xff\xd9"):
        return ".jpg"

    if contents.startswith(PNG_SIGNATURE):
        offset = len(PNG_SIGNATURE)
        has_header = False
        has_image_data = False
        while offset + 12 <= len(contents):
            chunk_length = int.from_bytes(contents[offset : offset + 4], "big")
            chunk_type = contents[offset + 4 : offset + 8]
            chunk_end = offset + 12 + chunk_length
            if chunk_end > len(contents):
                return None
            chunk_data = contents[offset + 8 : offset + 8 + chunk_length]
            chunk_crc = int.from_bytes(contents[offset + 8 + chunk_length : chunk_end], "big")
            if zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF != chunk_crc:
                return None
            if offset == len(PNG_SIGNATURE):
                if chunk_type != b"IHDR" or chunk_length != 13:
                    return None
                has_header = True
            elif chunk_type == b"IDAT":
                has_image_data = True
            elif chunk_type == b"IEND":
                return (
                    ".png"
                    if chunk_length == 0
                    and chunk_end == len(contents)
                    and has_header
                    and has_image_data
                    else None
                )
            offset = chunk_end
        return None

    if contents.startswith((b"GIF87a", b"GIF89a")):
        if len(contents) >= 14 and contents.endswith(b";"):
            return ".gif"
        return None

    if (
        len(contents) >= 20
        and contents[:4] == b"RIFF"
        and contents[8:12] == b"WEBP"
    ):
        riff_length = int.from_bytes(contents[4:8], "little") + 8
        chunk_type = contents[12:16]
        chunk_length = int.from_bytes(contents[16:20], "little")
        chunk_end = 20 + chunk_length + (chunk_length % 2)
        if (
            riff_length == len(contents)
            and chunk_type in {b"VP8 ", b"VP8L", b"VP8X"}
            and chunk_end == len(contents)
        ):
            return ".webp"
    return None


def image_dimensions(contents: bytes, extension: str) -> tuple[int, int]:
    if extension == ".png" and len(contents) >= 24:
        return struct.unpack(">II", contents[16:24])
    if extension == ".gif" and len(contents) >= 10:
        return int.from_bytes(contents[6:8], "little"), int.from_bytes(contents[8:10], "little")
    if extension == ".jpg":
        offset = 2
        while offset + 9 < len(contents):
            if contents[offset] != 0xff:
                offset += 1
                continue
            marker = contents[offset + 1]
            length = int.from_bytes(contents[offset + 2:offset + 4], "big")
            if marker in (0xc0, 0xc1, 0xc2, 0xc3, 0xc5, 0xc6, 0xc7, 0xc9, 0xca, 0xcb, 0xcd, 0xce, 0xcf):
                height = int.from_bytes(contents[offset + 5:offset + 7], "big")
                width = int.from_bytes(contents[offset + 7:offset + 9], "big")
                return width, height
            offset += 2 + length
    if extension == ".webp" and len(contents) >= 30:
        return int.from_bytes(contents[26:28], "little") & 0x3FFF, int.from_bytes(contents[28:30], "little") & 0x3FFF
    return 1, 1


def find_image_asset(db, image_url: str) -> MediaAsset | None:
    asset = db.scalar(
        select(MediaAsset).where(
            MediaAsset.storage_key == image_url,
            MediaAsset.deleted_at.is_(None),
        )
    )
    if asset or not CDN_BASE_URL or not image_url.startswith(f"{CDN_BASE_URL}/"):
        return asset
    storage_key = image_url[len(CDN_BASE_URL) + 1 :]
    if not storage_key or ".." in storage_key.split("/"):
        return None
    return db.scalar(
        select(MediaAsset).where(
            MediaAsset.storage_provider == "s3",
            MediaAsset.storage_key == storage_key,
            MediaAsset.deleted_at.is_(None),
        )
    )


def sync_product_relations(db, record: Product, product: dict) -> None:
    db.execute(ProductImage.__table__.delete().where(ProductImage.product_id == record.id))
    db.execute(PackageItem.__table__.delete().where(PackageItem.product_id == record.id))

    if product["category"] == "package":
        names = product["includes"] or []
        for sort_order, item_name in enumerate(names[:12]):
            db.add(PackageItem(product_id=record.id, item_name=item_name, quantity=1, sort_order=sort_order))

    image_url = product["image"]
    asset = find_image_asset(db, image_url)
    is_cdn_url = bool(CDN_BASE_URL and image_url.startswith(f"{CDN_BASE_URL}/"))
    if is_cdn_url and asset is None:
        raise ValueError("The uploaded image is no longer available.")
    if asset is None:
        if image_url.startswith("/images/"):
            parts = image_url.removeprefix("/images/").split("/")
            if not parts or any(part in {"", ".", ".."} for part in parts) or any(char in image_url for char in "\\?#"):
                raise ValueError("Image must use a safe app-owned path.")
            data = b""
        elif image_url.startswith("/uploads/"):
            parts = image_url.removeprefix("/uploads/").split("/")
            if not parts or any(part in {"", ".", ".."} for part in parts) or any(char in image_url for char in "\\?#"):
                raise ValueError("Image must use a safe app-owned path.")
            upload_root = Path(UPLOAD_DIR).resolve()
            candidate = (upload_root / Path(*parts)).resolve()
            try:
                candidate.relative_to(upload_root)
            except ValueError as error:
                raise ValueError("Image must use a safe app-owned path.") from error
            if not candidate.is_file():
                raise ValueError("Uploaded image was not found.")
            data = candidate.read_bytes()
            try:
                data, extension, mime, width, height = sanitize_image(data)
            except InvalidImage as error:
                raise ValueError("Uploaded image is not a valid supported image.") from error
        else:
            raise ValueError("Image must reference an app-owned path or uploaded media asset.")
        if image_url.startswith("/images/"):
            extension = None
            width, height = (1, 1)
            mime = "image/png"
        checksum = hashlib.sha256(data or image_url.encode("utf-8")).hexdigest()
        existing = db.scalar(
            select(MediaAsset).where(
                MediaAsset.checksum_sha256 == checksum,
                MediaAsset.storage_provider == "local",
                MediaAsset.origin == "admin",
                MediaAsset.deleted_at.is_(None),
            )
        )
        if existing:
            existing.storage_key = image_url
            existing.alt_text = product["name"]
            asset = existing
        else:
            asset = MediaAsset(
                storage_provider="local", storage_key=image_url,
                checksum_sha256=checksum,
                mime_type=mime, size_bytes=len(data) or 1, width=width, height=height,
                alt_text=product["name"], origin="admin",
            )
            db.add(asset)
            db.flush()
    db.add(ProductImage(product_id=record.id, media_asset_id=asset.id, sort_order=0))


def remove_unreferenced_upload(db, image_url: str, excluded_product_id: str | None = None):
    asset = find_image_asset(db, image_url)
    if asset is None:
        if not image_url.startswith("/uploads/"):
            return
        upload_root = Path(UPLOAD_DIR).resolve()
        candidate = (upload_root / image_url.removeprefix("/uploads/")).resolve()
        try:
            candidate.relative_to(upload_root)
        except ValueError:
            return
        candidate.unlink(missing_ok=True)
        return

    query = select(ProductImage.product_id).where(ProductImage.media_asset_id == asset.id)
    if excluded_product_id is not None:
        query = query.where(ProductImage.product_id != excluded_product_id)
    if db.scalar(query.limit(1)) is None:
        asset.deleted_at = datetime.now(UTC)
        db.commit()
        if asset.storage_provider == "local" and asset.storage_key.startswith("/uploads/"):
            upload_root = Path(UPLOAD_DIR).resolve()
            candidate = (upload_root / asset.storage_key.removeprefix("/uploads/")).resolve()
            try:
                candidate.relative_to(upload_root)
            except ValueError:
                return
            candidate.unlink(missing_ok=True)
        elif asset.storage_provider == "s3":
            try:
                media_storage.delete_public_object(asset.storage_key)
            except Exception:
                return


@products_bp.get("")
def list_products():
    with SessionLocal() as db:
        records = db.scalars(
            select(Product)
            .where(Product.deleted_at.is_(None), Product.status == "published")
            .order_by(Product.created_at, Product.id)
        ).all()
        return jsonify([product_dict(db, record) for record in records])


@products_bp.get("/images/config")
@require_admin
def image_upload_config():
    return jsonify(provider=MEDIA_STORAGE_PROVIDER, maxBytes=MAX_IMAGE_BYTES)


@products_bp.post("/images")
@require_admin
def upload_image():
    if MEDIA_STORAGE_PROVIDER == "s3" and request.is_json:
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(detail="A JSON upload request is required."), 422
        mime_type = body.get("mimeType")
        size_bytes = body.get("sizeBytes")
        if mime_type not in ALLOWED_IMAGE_MIME_TYPES:
            return jsonify(detail="Use a JPEG, PNG, WebP, or GIF image."), 415
        if isinstance(size_bytes, bool) or not isinstance(size_bytes, int) or not 1 <= size_bytes <= MAX_IMAGE_BYTES:
            return jsonify(detail="Images must be between 1 byte and 5 MB."), 413

        now = datetime.now(UTC)
        with SessionLocal() as db:
            pending_count = db.scalar(
                select(func.count(MediaUpload.id)).where(
                    MediaUpload.status == "pending",
                    MediaUpload.expires_at > now,
                )
            )
            if pending_count >= 10:
                return jsonify(detail="Too many uploads are pending. Please finish or retry them shortly."), 429

            upload_id = str(uuid4())
            storage_key = f"staging/{upload_id}"
            try:
                presigned = media_storage.create_upload_form(
                    storage_key,
                    mime_type,
                    MAX_IMAGE_BYTES,
                    MEDIA_UPLOAD_TTL_SECONDS,
                )
            except Exception:
                return jsonify(detail="Image storage is temporarily unavailable."), 503
            upload = MediaUpload(
                id=upload_id,
                storage_key=storage_key,
                mime_type=mime_type,
                requested_size_bytes=size_bytes,
                status="pending",
                uploaded_by_admin_id=getattr(g, "current_admin_id", None),
                expires_at=now + timedelta(seconds=MEDIA_UPLOAD_TTL_SECONDS),
            )
            db.add(upload)
            db.commit()
        return jsonify(
            uploadId=upload_id,
            uploadUrl=presigned["url"],
            fields=presigned["fields"],
            expiresIn=MEDIA_UPLOAD_TTL_SECONDS,
        ), 201

    image = request.files.get("image")
    if image is None:
        return jsonify(detail="An image file is required."), 422

    contents = image.read(MAX_IMAGE_BYTES + 1)
    if len(contents) > MAX_IMAGE_BYTES:
        return jsonify(detail="Images must not exceed 5 MB."), 413
    try:
        contents, extension, mime_type, width, height = sanitize_image(contents)
    except InvalidImage:
        return jsonify(detail="Use a valid JPEG, PNG, WebP, or GIF image."), 415
    if len(contents) > MAX_IMAGE_BYTES:
        return jsonify(detail="Images must not exceed 5 MB after processing."), 413

    checksum = hashlib.sha256(contents).hexdigest()
    with SessionLocal() as db:
        existing = db.scalar(
            select(MediaAsset).where(
                MediaAsset.checksum_sha256 == checksum,
                MediaAsset.origin == "admin",
                MediaAsset.deleted_at.is_(None),
            )
        )
        if existing:
            return jsonify(
                image=media_storage.public_image_url(existing.storage_key, existing.storage_provider),
                assetId=existing.id,
                mimeType=existing.mime_type,
                width=existing.width,
                height=existing.height,
            ), 201

    directory = Path(UPLOAD_DIR)
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{extension}"
    storage_key = f"/uploads/{filename}"
    file_path = directory / filename
    file_path.write_bytes(contents)
    with SessionLocal() as db:
        asset = MediaAsset(
            storage_provider="local",
            storage_key=storage_key,
            checksum_sha256=checksum,
            mime_type=mime_type,
            size_bytes=len(contents),
            width=width,
            height=height,
            origin="admin",
            uploaded_by_admin_id=getattr(g, "current_admin_id", None),
        )
        db.add(asset)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            file_path.unlink(missing_ok=True)
            existing = db.scalar(
                select(MediaAsset).where(
                    MediaAsset.checksum_sha256 == checksum,
                    MediaAsset.origin == "admin",
                    MediaAsset.deleted_at.is_(None),
                )
            )
            if existing is None:
                raise
            asset = existing
        return jsonify(
            image=media_storage.public_image_url(asset.storage_key, asset.storage_provider),
            assetId=asset.id,
            mimeType=asset.mime_type,
            width=asset.width,
            height=asset.height,
        ), 201


@products_bp.post("/images/<upload_id>/complete")
@require_admin
def complete_image_upload(upload_id: str):
    staged_key = None
    final_key = None
    with SessionLocal() as db:
        upload = db.scalar(
            select(MediaUpload).where(MediaUpload.id == upload_id).with_for_update()
        )
        if upload is None:
            return jsonify(detail="Upload not found."), 404
        if upload.uploaded_by_admin_id is not None and upload.uploaded_by_admin_id != getattr(g, "current_admin_id", None):
            return jsonify(detail="Upload not found."), 404
        if upload.status == "completed" and upload.media_asset_id:
            asset = db.get(MediaAsset, upload.media_asset_id)
            if asset and asset.deleted_at is None:
                return jsonify(
                    image=media_storage.public_image_url(asset.storage_key, asset.storage_provider),
                    assetId=asset.id,
                    mimeType=asset.mime_type,
                    width=asset.width,
                    height=asset.height,
                )
        if upload.status != "pending":
            return jsonify(detail="This upload is no longer available."), 410
        now = datetime.now(UTC)
        expires_at = upload.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)
        if expires_at <= now:
            upload.status = "expired"
            staged_key = upload.storage_key
            db.commit()
            try:
                media_storage.delete_staged_object(staged_key)
            except Exception:
                pass
            return jsonify(detail="The upload expired. Please choose the image again."), 410

        staged_key = upload.storage_key
        try:
            contents, staged_mime = media_storage.read_staged_object(staged_key, MAX_IMAGE_BYTES)
        except media_storage.StorageObjectNotFound:
            upload.status = "failed"
            db.commit()
            return jsonify(detail="The uploaded image was not found. Please try again."), 422
        except Exception:
            return jsonify(detail="Image storage is temporarily unavailable."), 503

        if len(contents) > MAX_IMAGE_BYTES:
            upload.status = "failed"
            db.commit()
            try:
                media_storage.delete_staged_object(staged_key)
            except Exception:
                pass
            return jsonify(detail="Images must not exceed 5 MB."), 413
        if len(contents) != upload.requested_size_bytes or staged_mime != upload.mime_type:
            upload.status = "failed"
            db.commit()
            try:
                media_storage.delete_staged_object(staged_key)
            except Exception:
                pass
            return jsonify(detail="The uploaded file did not match its upload request."), 422

        try:
            contents, extension, actual_mime, width, height = sanitize_image(contents)
        except InvalidImage:
            upload.status = "failed"
            db.commit()
            try:
                media_storage.delete_staged_object(staged_key)
            except Exception:
                pass
            return jsonify(detail="Use a valid JPEG, PNG, WebP, or GIF image."), 415
        if actual_mime != upload.mime_type:
            upload.status = "failed"
            db.commit()
            try:
                media_storage.delete_staged_object(staged_key)
            except Exception:
                pass
            return jsonify(detail="The file contents do not match the selected image type."), 415
        if len(contents) > MAX_IMAGE_BYTES:
            upload.status = "failed"
            db.commit()
            try:
                media_storage.delete_staged_object(staged_key)
            except Exception:
                pass
            return jsonify(detail="Images must not exceed 5 MB after processing."), 413

        checksum = hashlib.sha256(contents).hexdigest()
        asset = db.scalar(
            select(MediaAsset).where(
                MediaAsset.checksum_sha256 == checksum,
                MediaAsset.origin == "admin",
                MediaAsset.deleted_at.is_(None),
            )
        )
        if asset is None:
            final_key = f"products/{upload.id}{extension}"
            try:
                media_storage.store_public_object(final_key, contents, actual_mime, checksum)
            except Exception:
                return jsonify(detail="Image storage is temporarily unavailable."), 503
            asset = MediaAsset(
                storage_provider="s3",
                storage_key=final_key,
                checksum_sha256=checksum,
                mime_type=actual_mime,
                size_bytes=len(contents),
                width=width,
                height=height,
                origin="admin",
                uploaded_by_admin_id=upload.uploaded_by_admin_id,
            )
            db.add(asset)
            db.flush()
        upload.status = "completed"
        upload.media_asset_id = asset.id
        upload.completed_at = now
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            if final_key:
                try:
                    media_storage.delete_public_object(final_key)
                except Exception:
                    pass
            raise

        try:
            media_storage.delete_staged_object(staged_key)
        except Exception:
            pass
        return jsonify(
            image=media_storage.public_image_url(asset.storage_key, asset.storage_provider),
            assetId=asset.id,
            mimeType=asset.mime_type,
            width=asset.width,
            height=asset.height,
        )


@products_bp.post("")
@require_admin
def create_product():
    product, errors = validate_product(request.get_json(silent=True))
    if errors:
        return product_validation_error(errors)

    with SessionLocal() as db:
        if db.scalar(select(Product.id).where(Product.slug == product["id"])):
            return jsonify(detail="A product with this ID already exists."), 409
        record = Product(
            slug=product["id"], kind=product["category"], name=product["name"],
            description=product["description"], base_price_kes=product["price"],
            status="published", published_at=datetime.now(UTC),
        )
        db.add(record)
        db.flush()
        try:
            sync_product_relations(db, record, product)
        except ValueError as error:
            db.rollback()
            return product_validation_error([{"field": "image", "message": str(error)}])
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            return jsonify(detail="A product with this ID already exists."), 409
        db.refresh(record)
        response = jsonify(product_dict(db, record))
        response.status_code = 201
        response.headers["Location"] = url_for("products.update_product", product_id=record.slug)
        return response


@products_bp.put("/<product_id>")
@require_admin
def update_product(product_id: str):
    with SessionLocal() as db:
        record = db.scalar(select(Product).where(Product.slug == product_id, Product.deleted_at.is_(None)))
        if not record:
            return jsonify(detail="Product not found."), 404

        product, errors = validate_product(request.get_json(silent=True))
        if errors:
            return product_validation_error(errors)
        if product_id != product["id"]:
            return product_validation_error(
                [{"field": "id", "message": "Product ID cannot be changed."}]
            )

        previous_image = main_image(db, record)
        record.kind = product["category"]
        record.name = product["name"]
        record.description = product["description"]
        record.base_price_kes = product["price"]
        try:
            sync_product_relations(db, record, product)
        except ValueError as error:
            db.rollback()
            return product_validation_error([{"field": "image", "message": str(error)}])
        db.commit()
        db.refresh(record)
        current_image = main_image(db, record)
        if previous_image != current_image:
            remove_unreferenced_upload(db, previous_image, excluded_product_id=record.id)
        return jsonify(product_dict(db, record))


@products_bp.delete("/<product_id>")
@require_admin
def delete_product(product_id: str):
    with SessionLocal() as db:
        record = db.scalar(select(Product).where(Product.slug == product_id, Product.deleted_at.is_(None)))
        if not record:
            return jsonify(detail="Product not found."), 404
        previous_image = main_image(db, record)
        db.execute(ProductImage.__table__.delete().where(ProductImage.product_id == record.id))
        record.deleted_at = datetime.now(UTC)
        db.commit()
        remove_unreferenced_upload(db, previous_image)
        return "", 204