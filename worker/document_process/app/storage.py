import boto3
from botocore.config import Config

from app.config import settings

# boto3 ajoute un checksum à chaque envoi depuis la 1.36 ; le stockage le refuse (XAmzContentSHA256Mismatch).
CHECKSUMS = {"request_checksum_calculation": "when_required", "response_checksum_validation": "when_required"}


class RustFsStorage:
    """RustFS est compatible S3 - un client boto3 classique lui parle
    directement, pas besoin d'un SDK dédié à RustFS."""

    def __init__(self) -> None:
        self._client = boto3.client(
            "s3",
            endpoint_url=settings.AWS_ENDPOINT_URL,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            verify=settings.ssl_verify,
            config=Config(**CHECKSUMS),
        )
        self._bucket = settings.AWS_S3_BUCKET_NAME

    def get_object(self, key: str) -> bytes:
        response = self._client.get_object(Bucket=self._bucket, Key=key)
        return response["Body"].read()

    def put_object(self, key: str, data: bytes, content_type: str = "application/octet-stream") -> None:
        # Le bucket existe déjà : un document ne peut être traité que s'il a
        # d'abord été uploadé par le backend (voir S3Connector.upload côté
        # backend, qui le crée si besoin).
        self._client.put_object(Bucket=self._bucket, Key=key, Body=data, ContentType=content_type)

    def delete_objects(self, keys: list[str]) -> None:
        """Supprime des objets (les images temporaires de pages confiées aux pods d'OCR)."""
        for start in range(0, len(keys), 1000):
            self._client.delete_objects(
                Bucket=self._bucket,
                Delete={"Objects": [{"Key": key} for key in keys[start : start + 1000]], "Quiet": True},
            )


storage = RustFsStorage()
