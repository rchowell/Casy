import random


def blob_size(rng: random.Random) -> int:
    roll = rng.random()
    if roll < 0.70:
        return rng.randint(0, 64)
    if roll < 0.90:
        return rng.randint(1024, 4 * 1024)
    return rng.randint(16 * 1024, 64 * 1024)

def random_rows(rng: random.Random, seq: int) -> list[dict]:
    # Each row is like an 'item' from a typical TPC-H table (e.g., LINEITEM or PART)
    rows = []
    for j in range(rng.randint(1, 8)):
        item = {
            "orderkey": seq * 1000 + j,
            "partkey": rng.randint(1, 100000),
            "suppkey": rng.randint(1, 10000),
            "linenumber": j + 1,
            "quantity": rng.randint(1, 50),
            "extendedprice": float(rng.randint(100, 10000)),
            "discount": round(rng.uniform(0, 0.1), 2),
            "tax": round(rng.uniform(0, 0.08), 2),
            "returnflag": rng.choice(["R", "A", "N"]),
            "linestatus": rng.choice(["O", "F", "P"]),
            "shipdate": f"1997-{rng.randint(1,12):02d}-{rng.randint(1,28):02d}",
            "commitdate": f"1997-{rng.randint(1,12):02d}-{rng.randint(1,28):02d}",
            "receiptdate": f"1997-{rng.randint(1,12):02d}-{rng.randint(1,28):02d}",
            "shipinstruct": rng.choice([
                "DELIVER IN PERSON",
                "TAKE BACK RETURN",
                "COLLECT COD",
                "NONE"
            ]),
            "shipmode": rng.choice([
                "REG AIR",
                "AIR",
                "RAIL",
                "TRUCK",
                "MAIL",
                "FOB"
            ]),
            "comment": rng.choice([
                "special requests",
                "regular shipment",
                "quick delivery",
                "handle with care"
            ]),
            "blob": rng.randbytes(blob_size(rng)).hex(),
        }
        rows.append(item)
    return rows
