from __future__ import annotations

from collections.abc import Iterator

import orjson
from uuid_extensions import uuid7

from casy.error import Absent, Conflict, Error
from casy.store import Store


class Database:

    def __init__(self, store: Store) -> None:
        self._store = store

    def insert(self, rows: list[dict]) -> None:
        if not rows:
            return

        # 1. Write the new data file
        data_file_key = f"data/{uuid7()}.jsonl"
        data_file_body = b"\n".join([orjson.dumps(row) for row in rows]) + b"\n"
        self._store.put(data_file_key, data_file_body)

        for _ in range(3):

            # 2. Load the current manifest
            try:
                curr_head, etag = self._store.get("HEAD")
            except Absent:
                etag = None
                curr_manifest = { "files": [] }
            else:
                curr_head = orjson.loads(curr_head)
                curr_manifest, _ = self._store.get(curr_head["manifest"])
                curr_manifest = orjson.loads(curr_manifest)

            # 3. Update the manifest file
            next_manifest = { "files": curr_manifest["files"] + [data_file_key] }
            next_manifest_key = f"manifests/{uuid7()}.json"
            next_manifest_body = orjson.dumps(next_manifest)
            self._store.put(next_manifest_key, next_manifest_body)

            # 4. Update the manifest pointer
            try:
                next_head = orjson.dumps({ "manifest": next_manifest_key })
                if etag is None:
                    self._store.put_if_absent("HEAD", next_head)
                else:
                    self._store.put_if_match("HEAD", next_head, etag)
                return
            except Conflict:
                continue

        raise Error("Commit failed after 3 attempts")
        

    def scan(self) -> Iterator[dict]:
        try:
            curr_head, _ = self._store.get("HEAD")
        except Absent:
            curr_manifest = { "files": [] }
        else:
            curr_head = orjson.loads(curr_head)
            curr_manifest, _ = self._store.get(curr_head["manifest"])
            curr_manifest = orjson.loads(curr_manifest)

        for file in curr_manifest["files"]:
            jsonl_bytes, _ = self._store.get(file)
            for line in jsonl_bytes.splitlines():
                if line.strip():
                    yield orjson.loads(line)
