from app.core.config import (
    CDN_BASE_URL,
    MEDIA_STORAGE_PROVIDER,
    S3_ASSET_BUCKET,
    S3_ENDPOINT_URL,
    S3_REGION,
    S3_UPLOAD_BUCKET,
)


class StorageObjectNotFound(Exception):
    pass


def _client():
    import boto3

    options = {"region_name": S3_REGION}
    if S3_ENDPOINT_URL:
        options["endpoint_url"] = S3_ENDPOINT_URL
    return boto3.client("s3", **options)


def public_image_url(storage_key: str, provider: str | None = None) -> str:
    provider = provider or MEDIA_STORAGE_PROVIDER
    if provider == "s3":
        return f"{CDN_BASE_URL}/{storage_key}"
    if storage_key.startswith(("/uploads/", "/images/")):
        return storage_key
    return f"/uploads/{storage_key.lstrip('/')}"


def create_upload_form(storage_key: str, mime_type: str, max_bytes: int, expires_in: int) -> dict:
    return _client().generate_presigned_post(
        Bucket=S3_UPLOAD_BUCKET,
        Key=storage_key,
        Fields={"Content-Type": mime_type},
        Conditions=[
            {"Content-Type": mime_type},
            ["content-length-range", 1, max_bytes],
        ],
        ExpiresIn=expires_in,
    )


def read_staged_object(storage_key: str, max_bytes: int) -> tuple[bytes, str | None]:
    from botocore.exceptions import ClientError

    try:
        response = _client().get_object(Bucket=S3_UPLOAD_BUCKET, Key=storage_key)
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") in {"NoSuchKey", "404", "NotFound"}:
            raise StorageObjectNotFound from error
        raise
    return response["Body"].read(max_bytes + 1), response.get("ContentType")


def store_public_object(storage_key: str, contents: bytes, mime_type: str, checksum: str) -> None:
    _client().put_object(
        Bucket=S3_ASSET_BUCKET,
        Key=storage_key,
        Body=contents,
        ContentType=mime_type,
        CacheControl="public, max-age=31536000, immutable",
        Metadata={"sha256": checksum},
    )


def delete_staged_object(storage_key: str) -> None:
    _client().delete_object(Bucket=S3_UPLOAD_BUCKET, Key=storage_key)


def delete_public_object(storage_key: str) -> None:
    _client().delete_object(Bucket=S3_ASSET_BUCKET, Key=storage_key)