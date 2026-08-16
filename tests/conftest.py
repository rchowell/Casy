import os
from uuid import uuid4

import boto3
import pytest
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError, EndpointConnectionError

from casy.database import Database
from casy.store import Store


def _s3_client():
    return boto3.client(
        "s3",
        endpoint_url=os.environ.get("CASY_S3_ENDPOINT", "http://127.0.0.1:9000"),
        aws_access_key_id=os.environ.get("CASY_S3_ACCESS_KEY", "minioadmin"),
        aws_secret_access_key=os.environ.get("CASY_S3_SECRET_KEY", "minioadmin"),
        region_name="us-east-1",
        config=Config(
            s3={"addressing_style": "path"},
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        ),
    )


@pytest.fixture
def s3():
    client = _s3_client()
    try:
        client.list_buckets()
    except (BotoCoreError, ClientError, EndpointConnectionError) as exc:
        pytest.skip(f"MinIO is not reachable: {exc}")
    return client


@pytest.fixture
def bucket(s3):
    name = f"casy-{uuid4().hex}"
    s3.create_bucket(Bucket=name)
    try:
        yield name
    finally:
        listing = s3.list_objects_v2(Bucket=name)
        for obj in listing.get("Contents", []):
            s3.delete_object(Bucket=name, Key=obj["Key"])
        s3.delete_bucket(Bucket=name)


@pytest.fixture
def store(s3, bucket):
    return Store(bucket, s3)


@pytest.fixture
def db(store):
    return Database(store)
