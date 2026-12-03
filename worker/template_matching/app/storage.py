import boto3
from botocore.config import Config

from app.config import settings

# boto3 ajoute un checksum à chaque envoi depuis la 1.36 ; le stockage le refuse (XAmzContentSHA256Mismatch).
CHECKSUMS = {"request_checksum_calculation": "when_required", "response_checksum_validation": "when_required"}

_client = None


def get_bytes(key: str) -> bytes:
    """Un objet du bucket : la capture d'une page de dossier ou d'une page d'exemple."""
    global _client
    if _client is None:
        # Créé au premier usage : rien ne se connecte à l'import, et un test n'a jamais besoin d'un stockage.
        _client = boto3.client(
            "s3",
            endpoint_url=settings.AWS_ENDPOINT_URL,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            verify=settings.ssl_verify,
            config=Config(**CHECKSUMS),
        )
    return _client.get_object(Bucket=settings.AWS_S3_BUCKET_NAME, Key=key)["Body"].read()
