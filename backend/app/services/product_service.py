from sqlalchemy import select

from app.models.catalogue import PackageItem, Product, ProductImage
from app.models.media import MediaAsset


def get_public_product(db, record):
    image = db.scalar(
        select(MediaAsset.storage_key)
        .join(ProductImage, ProductImage.media_asset_id == MediaAsset.id)
        .where(ProductImage.product_id == record.id)
        .order_by(ProductImage.sort_order)
        .limit(1)
    )
    includes = None
    if record.kind == "package":
        includes = db.scalars(
            select(PackageItem.item_name)
            .where(PackageItem.product_id == record.id)
            .order_by(PackageItem.sort_order)
        ).all()
    return {
        "id": record.slug,
        "name": record.name,
        "category": record.kind,
        "price": record.base_price_kes,
        "image": image or "",
        "description": record.description,
        "includes": list(includes) if includes is not None else None,
    }
