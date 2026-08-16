import random

from casy.database import Database
from tests.helpers import random_rows


def test_insert_and_scan_100_writes_various_sizes(db: Database):
    rng = random.Random(42)
    expected: list[dict] = []

    for i in range(100):
        rows = random_rows(rng, i)
        expected.extend(rows)
        db.insert(rows)

    assert list(db.scan()) == expected
