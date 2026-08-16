from collections.abc import Generator

from botocore.exceptions import ClientError
from types_boto3_s3.client import S3Client
from types_boto3_s3.type_defs import GetObjectOutputTypeDef

from casy.error import Absent, Conflict


class Store:

    def __init__(self, bucket: str, client: S3Client) -> None:
        self._bucket = bucket
        self._client = client

    def get(self, key: str) -> (bytes, str):
        try:
            res: GetObjectOutputTypeDef = self._client.get_object(
                Bucket=self._bucket,
                Key=key
            )
            return res['Body'].read(), res['ETag']
        except ClientError as e:
            code = e.response["Error"].get("Code")
            if code == "NoSuchKey":
                raise Absent()
            else:
                raise

    def put(self, key: str, body: bytes) -> None:
        self._client.put_object(
            Bucket=self._bucket,
            Key=key,
            Body=body,
        )

    def put_if_match(self, key: str, body: bytes, etag: str) -> None:
        try:
            self._client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=body,
                IfMatch=etag
            )
        except ClientError as e:
            code = e.response["Error"].get("Code")
            if code == "PreconditionFailed" or code == "ConditionalRequestConflict":
                raise Conflict
            else:
                raise

    def put_if_absent(self, key: str, body: bytes) -> None:
        try:
            self._client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=body,
                IfNoneMatch="*",
            )
        except ClientError as e:
            code = e.response["Error"].get("Code")
            if code == "PreconditionFailed" or code == "ConditionalRequestConflict":
                raise Conflict
            else:
                raise

    def list(self, prefix: str) -> Generator[str]:
        ...
