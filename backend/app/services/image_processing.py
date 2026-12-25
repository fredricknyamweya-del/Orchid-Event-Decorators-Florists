import warnings
from io import BytesIO

from PIL import Image, ImageOps


MAX_IMAGE_PIXELS = 40_000_000
SUPPORTED_FORMATS = {
    "JPEG": (".jpg", "image/jpeg"),
    "PNG": (".png", "image/png"),
    "WEBP": (".webp", "image/webp"),
    "GIF": (".gif", "image/gif"),
}


class InvalidImage(ValueError):
    pass


def sanitize_image(contents: bytes) -> tuple[bytes, str, str, int, int]:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(contents)) as source:
                image_format = source.format
                if image_format not in SUPPORTED_FORMATS:
                    raise InvalidImage("Use a JPEG, PNG, WebP, or GIF image.")
                width, height = source.size
                if width < 1 or height < 1 or width * height > MAX_IMAGE_PIXELS:
                    raise InvalidImage("Image dimensions exceed the allowed limit.")
                if getattr(source, "n_frames", 1) != 1:
                    raise InvalidImage("Animated images are not supported.")
                source.verify()

            with Image.open(BytesIO(contents)) as source:
                source.load()
                image = ImageOps.exif_transpose(source)
                width, height = image.size
                if image_format == "JPEG" and image.mode not in {"L", "RGB"}:
                    image = image.convert("RGB")
                output = BytesIO()
                options = {"optimize": True}
                if image_format in {"JPEG", "WEBP"}:
                    options["exif"] = b""
                if image_format == "WEBP":
                    options["quality"] = 90
                image.save(output, format=image_format, **options)
    except InvalidImage:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning, OSError, ValueError) as error:
        raise InvalidImage("The uploaded file is not a valid supported image.") from error

    extension, mime_type = SUPPORTED_FORMATS[image_format]
    return output.getvalue(), extension, mime_type, width, height