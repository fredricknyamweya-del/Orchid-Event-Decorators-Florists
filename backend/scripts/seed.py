from app.core.database import Base, SessionLocal, engine
from app.models.product import Product


PRODUCTS = [
    {
        "id": "classic-red-roses",
        "name": "Classic Red Roses",
        "category": "bouquet",
        "price": 4500,
        "image": "/images/bouquets/classic-red-roses.jpg",
        "description": "A timeless gathering of richly coloured red roses.",
    },
    {
        "id": "blush-peonies",
        "name": "Blush Peonies",
        "category": "bouquet",
        "price": 6500,
        "image": "/images/bouquets/blush-peonies.jpg",
        "description": "Soft blush peonies arranged with an airy, romantic feel.",
    },
    {
        "id": "spring-tulips",
        "name": "Spring Tulips",
        "category": "bouquet",
        "price": 3800,
        "image": "/images/bouquets/spring-tulips.jpg",
        "description": "Fresh seasonal tulips in a bright, joyful palette.",
    },
    {
        "id": "white-lilies",
        "name": "White Lilies",
        "category": "bouquet",
        "price": 4200,
        "image": "/images/bouquets/white-lilies.jpg",
        "description": "Elegant white lilies with a clean, graceful silhouette.",
    },
    {
        "id": "sunshine-sunflowers",
        "name": "Sunshine Sunflowers",
        "category": "bouquet",
        "price": 3500,
        "image": "/images/bouquets/sunshine-sunflowers.jpg",
        "description": "Golden sunflowers arranged to bring a little sunshine.",
    },
    {
        "id": "purple-orchids",
        "name": "Purple Orchids",
        "category": "bouquet",
        "price": 5500,
        "image": "/images/bouquets/purple-orchids.jpg",
        "description": "Sculptural purple orchids with a polished finish.",
    },
    {
        "id": "thoughtful-moment",
        "name": "Thoughtful Moment",
        "category": "package",
        "price": 6500,
        "image": "/images/packages/thoughtful-moment.jpg",
        "description": "A considered little collection for a meaningful day.",
        "includes": ["Seasonal bouquet", "Handwritten message card"],
    },
    {
        "id": "celebration-box",
        "name": "Celebration Box",
        "category": "package",
        "price": 9500,
        "image": "/images/packages/celebration-box.jpg",
        "description": "A joyful gift set made for a special celebration.",
        "includes": ["Signature bouquet", "Gift box", "Handwritten message card"],
    },
    {
        "id": "orchid-keepsake",
        "name": "Orchid Keepsake",
        "category": "package",
        "price": 12500,
        "image": "/images/packages/orchid-keepsake.jpg",
        "description": "A lasting gesture with elegant orchid stems.",
        "includes": ["Potted orchid", "Ceramic planter", "Care card"],
    },
]


def seed_products():
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.query(Product).count():
            print("Catalogue already contains products; no changes made.")
            return
        db.add_all(Product(**product) for product in PRODUCTS)
        db.commit()
        print(f"Added {len(PRODUCTS)} products to the catalogue.")


if __name__ == "__main__":
    seed_products()