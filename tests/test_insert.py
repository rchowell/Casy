import json
import random
import re

from casy.database import Database
from casy.store import Store

from tests.helpers import random_rows

DATA_FILE_KEY = re.compile(r"^data/[0-9a-f-]{36}\.jsonl$")
MANIFEST_KEY = re.compile(r"^manifests/[0-9a-f-]{36}\.json$")


def _committed_rows(store: Store) -> tuple[str, list[str], list[dict]]:
    head_body, _ = store.get("HEAD")
    head = json.loads(head_body)
    manifest_key = head["manifest"]
    manifest_body, _ = store.get(manifest_key)
    files = json.loads(manifest_body)["files"]

    rows: list[dict] = []
    for key in files:
        body, _ = store.get(key)
        for line in body.decode("utf-8").splitlines():
            if line:
                rows.append(json.loads(line))
    return manifest_key, files, rows


def test_100_writes_various_sizes(db: Database, store: Store):
    rng = random.Random(42)
    expected: list[dict] = []

    for i in range(100):
        rows = random_rows(rng, i)
        expected.extend(rows)
        db.insert(rows)

    manifest_key, files, committed = _committed_rows(store)

    assert MANIFEST_KEY.match(manifest_key)
    assert len(files) == 100
    assert all(DATA_FILE_KEY.match(key) for key in files)
    assert committed == expected
