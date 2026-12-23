import csv
import io
import random
import re

LIMIT = 100_000


def parse(text, upload=False):
    if upload:
        rows = csv.reader(io.StringIO(text.lstrip("\ufeff")), strict=True)
        tokens = []
        for row in rows:
            if not row:
                continue
            if len(row) != 1:
                raise ValueError("CSV needs one address column.")
            tokens.append(row[0].strip())
        if tokens and tokens[0].lower() == "address":
            tokens.pop(0)
    else:
        tokens = text.replace(",", " ").split()
    if not 1 <= len(tokens) <= LIMIT:
        raise ValueError("Enter 1 to 100,000 addresses.")
    result = []
    for i, token in enumerate(tokens, 1):
        if not re.fullmatch(r"(?:[0-9]{1,20}|0[xX][0-9a-fA-F]{1,16})", token):
            raise ValueError(f"Invalid decimal or hex address at entry {i}.")
        value = int(token, 16 if token.lower().startswith("0x") else 10)
        if value >= 2**64:
            raise ValueError(f"Address {i} exceeds 64 bits.")
        result.append(value)
    return result


def generate(kind, n, seed, stride=4, span=64):
    if not 1 <= n <= LIMIT or stride <= 0 or span <= 0:
        raise ValueError("Check workload length, stride and range.")
    if kind == "Random":
        rng = random.Random(seed)
        return [rng.randrange(span) for _ in range(n)]
    if kind == "Repeated":
        return [4 * (i % span) for i in range(n)]
    if kind == "Sequential":
        return [4 * i for i in range(n)]
    if kind == "Strided":
        return [stride * i for i in range(n)]
    raise ValueError("Unknown workload.")
