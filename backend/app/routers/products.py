from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import UPLOAD_DIR
from app.core.database import get_db
from app.models.product import Product
from app.routers.auth import require_admin
from app.schemas.product import ProductInput, ProductRead

router = APIRouter(prefix="/api/products", tags=["products"])
IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
MAX_IMAGE_BYTES = 5 * 1024 * 1024


@router.get("", response_model=list[ProductRead])
def list_products(db: Session = Depends(get_db)):
    return db.scalars(select(Product).order_by(Product.category, Product.name)).all()


@router.post("/images", dependencies=[Depends(require_admin)])
async def upload_image(image: UploadFile = File(...)):
    extension = IMAGE_TYPES.get(image.content_type or "")
    if not extension:
        raise HTTPException(status_code=415, detail="Use a JPEG, PNG, WebP, or GIF image.")

    contents = await image.read(MAX_IMAGE_BYTES + 1)
    if not contents or len(contents) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Images must be smaller than 5 MB.")

    directory = Path(UPLOAD_DIR)
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{extension}"
    (directory / filename).write_bytes(contents)
    return {"image": f"/uploads/{filename}"}


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(
    product: ProductInput,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    if db.get(Product, product.id):
        raise HTTPException(status_code=409, detail="A product with this ID already exists.")
    record = Product(**product.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.put("/{product_id}", response_model=ProductRead)
def update_product(
    product_id: str,
    product: ProductInput,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    if product_id != product.id:
        raise HTTPException(status_code=400, detail="Product ID cannot be changed.")
    record = db.get(Product, product_id)
    if not record:
        raise HTTPException(status_code=404, detail="Product not found.")
    for key, value in product.model_dump().items():
        setattr(record, key, value)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: str,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
):
    record = db.get(Product, product_id)
    if not record:
        raise HTTPException(status_code=404, detail="Product not found.")
    db.delete(record)
    db.commit()