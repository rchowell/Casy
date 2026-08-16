from casy.database import Database


def test_scan_empty(db: Database):
    assert list(db.scan()) == []


def test_scan_returns_inserted_rows(db: Database):
    first = [{"id": 1, "v": "a"}]
    second = [{"id": 2, "v": "b"}, {"id": 3, "v": "c"}]
    db.insert(first)
    db.insert(second)
    assert list(db.scan()) == first + second
