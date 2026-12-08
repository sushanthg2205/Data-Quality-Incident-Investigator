
import os
import shutil
from pathlib import Path, PurePosixPath

import boto3


class S3Storage:
    """File storage supporting local mode and Amazon S3 mode."""

    def __init__(
        self,
        provider=None,
        bucket_name=None,
        local_root="data/local_object_storage",
        s3_client=None,
    ):
        self.provider = (
            provider or os.getenv("STORAGE_PROVIDER", "local")
        ).strip().lower()

        self.bucket_name = (
            bucket_name or os.getenv("S3_BUCKET_NAME", "")
        ).strip()

        self.local_root = Path(local_root)
        self.client = s3_client

        if self.provider not in ("local", "s3"):
            raise ValueError(
                "STORAGE_PROVIDER must be 'local' or 's3'."
            )

        if self.provider == "s3":
            if not self.bucket_name:
                raise ValueError(
                    "S3_BUCKET_NAME is required for S3 mode."
                )

            if self.client is None:
                region = (
                    os.getenv("AWS_REGION", "").strip()
                    or "ap-south-1"
                )

                profile = os.getenv("AWS_PROFILE", "").strip()

                if profile:
                    session = boto3.Session(
                        profile_name=profile,
                        region_name=region,
                    )
                else:
                    session = boto3.Session(
                        region_name=region,
                    )

                self.client = session.client("s3")

    @staticmethod
    def _validate_key(object_key):
        """Prevent absolute paths and directory traversal."""

        key = str(object_key).replace("\\", "/")
        parsed = PurePosixPath(key)

        if (
            not key
            or parsed.is_absolute()
            or ".." in parsed.parts
            or not parsed.parts
        ):
            raise ValueError("Invalid storage object key.")

        return parsed

    def upload_file(self, local_path, object_key=None):
        """Upload a file to local storage or Amazon S3."""

        source = Path(local_path)

        if not source.is_file():
            raise FileNotFoundError(
                f"Source file not found: {source}"
            )

        key = self._validate_key(
            object_key or source.name
        )

        if self.provider == "local":
            destination = self.local_root.joinpath(*key.parts)
            destination.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            shutil.copy2(source, destination)

            print(f"LOCAL UPLOAD SUCCESS: {destination}")

            return str(destination)

        self.client.upload_file(
            str(source),
            self.bucket_name,
            key.as_posix(),
        )

        print(
            f"S3 UPLOAD SUCCESS: "
            f"s3://{self.bucket_name}/{key.as_posix()}"
        )

        return f"s3://{self.bucket_name}/{key.as_posix()}"

    def download_file(self, object_key, destination_path):
        """Download a file from local storage or Amazon S3."""

        key = self._validate_key(object_key)
        destination = Path(destination_path)

        destination.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        if self.provider == "local":
            source = self.local_root.joinpath(*key.parts)

            if not source.is_file():
                raise FileNotFoundError(
                    f"Stored file not found: {source}"
                )

            shutil.copy2(source, destination)

            print(f"LOCAL DOWNLOAD SUCCESS: {destination}")

            return str(destination)

        self.client.download_file(
            self.bucket_name,
            key.as_posix(),
            str(destination),
        )

        print(
            f"S3 DOWNLOAD SUCCESS: "
            f"s3://{self.bucket_name}/{key.as_posix()}"
        )

        return str(destination)
