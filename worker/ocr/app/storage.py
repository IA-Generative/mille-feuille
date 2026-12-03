import boto3
from botocore.config import Config

from app.config import settings

# boto3 ajoute un checksum à chaque envoi depuis la 1.36 ; le stockage le refuse (XAmzContentSHA256Mismatch).
CHECKSUMS = {"request_checksum_calculation": "when_required", "response_checksum_validation": "when_required"}


class RustFsStorage:
    """What this pod needs of RustFS (S3-compatible): reading the image of a page."""

    def __init__(self) -> None:
        self._client = boto3.client(
            "s3",
            endpoint_url=settings.AWS_ENDPOINT_URL,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            verify=settings.ssl_verify,
            config=Config(
                connect_timeout=settings.STORAGE_CONNECT_TIMEOUT_SECONDS,
                read_timeout=settings.STORAGE_READ_TIMEOUT_SECONDS,
                retries={"max_attempts": 3, "mode": "standard"},
                **CHECKSUMS,
            ),
        )

    def get_object(self, key: str) -> bytes:
        return self._client.get_object(Bucket=settings.AWS_S3_BUCKET_NAME, Key=key)["Body"].read()


storage = RustFsStorage()
