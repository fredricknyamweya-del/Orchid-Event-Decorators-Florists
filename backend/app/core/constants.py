import os


SITE_NAME = "Orchid Event Planners"
SITE_URL = os.getenv("SITE_URL", "http://localhost:5173").strip().rstrip("/")
PHONE = "+254726794785"
ALT_PHONE = "+254774794785"
EMAIL = "orchidzevent@gmail.com"
ADDRESS = "Dagoretti Corner, off Ngong Road, Nairobi"
POSTAL_ADDRESS = "P.O. Box 1793-00902"

SERVICES = (
    "Tents and Decor",
    "Event Management",
    "Floral Decor",
    "End of Year Party Decor and Organization",
    "Wedding Planning and Decor",
    "Graduation Decor",
    "AGM Decor and Planning",
    "Birthday Parties",
    "Office Parties",
    "All Kinds of Decor Lighting",
    "Potted Plants",
)


def warn_missing_production_site_url() -> None:
    environment = (
        os.getenv("ENVIRONMENT")
        or os.getenv("APP_ENV")
        or os.getenv("FLASK_ENV")
        or ""
    ).strip().lower()
    if environment in {"production", "prod"} and not os.getenv("SITE_URL"):
        print(
            "[1;31mSEO CONFIGURATION ERROR: SITE_URL is missing in production. "
            "Set it to the public HTTPS origin.[0m",
            flush=True,
        )
