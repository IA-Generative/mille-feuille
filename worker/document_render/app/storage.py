import boto3
from botocore.config import Config

from app.config import settings

# boto3 ajoute un checksum à chaque envoi depuis la 1.36 ; le stockage le refuse (XAmzContentSHA256Mismatch).
CHECKSUMS = {"request_checksum_calculation": "when_required", "response_checksum_validation": "when_required"}


class RustFsStorage:
    """RustFS est compatible S3 : un client boto3 classique lui parle directement
    (même implémentation que les autres workers, mais ce worker écrit aussi : il
    dépose les documents générés)."""

    def __init__(self) -> None:
        self._client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            verify=settings.ssl_verify,
            config=Config(**CHECKSUMS),
        )
        self._bucket = settings.AWS_S3_BUCKET_NAME

    def get_object(self, key: str) -> bytes:
        return self._client.get_object(Bucket=self._bucket, Key=key)["Body"].read()

    def put_object(self, key: str, data: bytes, content_type: str) -> None:
        self._client.put_object(Bucket=self._bucket, Key=key, Body=data, ContentType=content_type)


storage = RustFsStorage()
