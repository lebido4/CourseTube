from datetime import timedelta
from io import BytesIO
from time import sleep
from urllib.parse import urlparse

from minio import Minio
from minio.error import S3Error

from app.core.config import settings


def _client(endpoint: str, secure: bool | None = None) -> Minio:
    endpoint = endpoint.replace("http://", "").replace("https://", "")
    return Minio(
        endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        secure=settings.minio_endpoint.startswith("https://") if secure is None else secure,
        region="us-east-1",
    )


minio_client = _client(settings.minio_endpoint)


def ensure_buckets() -> None:
    for _ in range(20):
        try:
            for bucket in [settings.minio_video_bucket, settings.minio_cover_bucket]:
                if not minio_client.bucket_exists(bucket):
                    minio_client.make_bucket(bucket)
            return
        except Exception:
            sleep(2)
    raise RuntimeError("MinIO is not available")


def upload_bytes(bucket: str, object_name: str, data: bytes, content_type: str) -> None:
    minio_client.put_object(
        bucket,
        object_name,
        BytesIO(data),
        length=len(data),
        content_type=content_type,
    )


def delete_object(bucket: str, object_name: str | None) -> None:
    if not object_name:
        return
    try:
        minio_client.remove_object(bucket, object_name)
    except S3Error:
        pass


def public_presigned_url(bucket: str, object_name: str | None) -> str | None:
    if not object_name:
        return None

    public = urlparse(settings.minio_public_url)
    public_client = _client(
        public.netloc,
        secure=public.scheme == "https",
    )
    return public_client.presigned_get_object(
        bucket,
        object_name,
        expires=timedelta(hours=2),
    )
