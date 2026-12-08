
import shutil
from pathlib import Path

import pytest
from src.aws.s3_storage import S3Storage


class MockS3Client:
    """Simulate S3 uploads and downloads using local files."""

    def __init__(self, storage_dir):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def upload_file(self, filename, bucket, key):
        destination = self.storage_dir / bucket / key
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(filename, destination)

    def download_file(self, bucket, key, filename):
        source = self.storage_dir / bucket / key
        if not source.is_file():
            raise FileNotFoundError(source)

        destination = Path(filename)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)


def test_local_upload_and_download(tmp_path):
    source = tmp_path / "incident.json"
    source.write_text('{"incidents": 41}', encoding="utf-8")

    storage = S3Storage(
        provider="local",
        local_root=tmp_path / "storage",
    )

    uploaded = storage.upload_file(source, "reports/incident.json")

    downloaded = storage.download_file(
        "reports/incident.json",
        tmp_path / "downloaded.json",
    )

    assert Path(uploaded).is_file()
    assert Path(downloaded).read_text(encoding="utf-8") == (
        '{"incidents": 41}'
    )


def test_local_upload_missing_file(tmp_path):
    storage = S3Storage(
        provider="local",
        local_root=tmp_path / "storage",
    )

    with pytest.raises(FileNotFoundError):
        storage.upload_file(tmp_path / "missing.json")


def test_invalid_object_key(tmp_path):
    source = tmp_path / "valid.json"
    source.write_text('{"test": true}', encoding="utf-8")

    storage = S3Storage(
        provider="local",
        local_root=tmp_path / "storage",
    )

    with pytest.raises(ValueError):
        storage.upload_file(
            source,
            "../outside.json",
        )
def test_mock_s3_upload_and_download(tmp_path):
    source = tmp_path / "incident.json"
    source.write_text('{"status": "investigated"}', encoding="utf-8")

    mock_client = MockS3Client(tmp_path / "mock_s3")

    storage = S3Storage(
        provider="s3",
        bucket_name="test-bucket",
        s3_client=mock_client,
    )

    uploaded = storage.upload_file(source, "reports/incident.json")

    downloaded = storage.download_file(
        "reports/incident.json",
        tmp_path / "s3_download.json",
    )

    assert uploaded == "s3://test-bucket/reports/incident.json"
    assert Path(downloaded).read_text(encoding="utf-8") == (
        '{"status": "investigated"}'
    )
