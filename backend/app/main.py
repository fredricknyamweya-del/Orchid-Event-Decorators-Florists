from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import (
    ADMIN_EMAIL,
    ADMIN_PASSWORD_HASH,
    FRONTEND_ORIGIN,
    SECRET_KEY,
    UPLOAD_DIR,
)
from app.core.database import Base, engine
from app.models.product import Product  # noqa: F401
from app.routers.auth import router as auth_router
from app.routers.products import router as products_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    if not SECRET_KEY or not ADMIN_EMAIL or not ADMIN_PASSWORD_HASH:
        raise RuntimeError(
            "Set SECRET_KEY, ADMIN_EMAIL, and ADMIN_PASSWORD_HASH before starting the API."
        )
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Orchid Florist API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
app.include_router(auth_router)
app.include_router(products_router)


@app.get("/health")
def health():
    return {"status": "ok"}