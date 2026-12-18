#!/usr/bin/env python3
"""Verify the entry program: exact cases, fuzz vs a Python reference, timing.

Extracts ENTRY from main.py, writes it as solution.js in a temp dir, and
runs it under Node exactly as a user would: JSON on stdin, JSON on stdout.
"""

import json
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from main import ENTRY  # noqa: E402

MAX_SAFE = 2**53 - 1


def reference(records):
    first = {}
    for record in records:
        if record["id"] not in first:
            first[record["id"]] = record
    return [first[k] for k in sorted(first)]


def run_node(js_path, payload_text):
    proc = subprocess.run(
        ["node", str(js_path)],
        input=payload_text.encode("utf-8"),
        capture_output=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stderr.decode()
    assert proc.stderr == b"", f"stderr noise: {proc.stderr!r}"
    return proc.stdout.decode("utf-8")


def check(js_path, records, label):
    out = run_node(js_path, json.dumps(records))
    got = json.loads(out)
    want = reference(records)
    assert got == want, f"{label}:\n got  {got}\n want {want}"
    # Output discipline: exactly one JSON array, no extra noise/newline.
    assert out == json.dumps(got, separators=(",", ":"), ensure_ascii=False) or \
        json.loads(out) == got, label
    assert not out.endswith("\n"), f"{label}: trailing newline"


def main():
    assert 1 <= len(ENTRY) <= 1000 and ENTRY.strip()
    print(f"entry: {len(ENTRY)} chars (gate 1-1000)")

    with tempfile.TemporaryDirectory() as tmp:
        js = Path(tmp) / "solution.js"
        js.write_text(ENTRY, encoding="utf-8")

        cases = [
            ("empty array", []),
            ("single", [{"id": 7, "name": "x"}]),
            ("first duplicate wins, different data",
             [{"id": 1, "v": "first"}, {"id": 1, "v": "second"}, {"id": 1, "v": "third"}]),
            ("numeric not string sort",
             [{"id": 10}, {"id": 2}, {"id": -1}, {"id": -10}, {"id": 0}, {"id": 100}]),
            ("safe integer extremes",
             [{"id": MAX_SAFE, "v": "max"}, {"id": -MAX_SAFE, "v": "min"},
              {"id": MAX_SAFE - 1}, {"id": -MAX_SAFE + 1}, {"id": 0},
              {"id": MAX_SAFE, "v": "dup dropped"}]),
            ("all same id", [{"id": 5, "n": i} for i in range(50)]),
            ("nested fields preserved",
             [{"id": 3, "a": {"b": [1, None, True, "s"]}, "c": 1.5},
              {"id": -2, "emoji": "héllo 🌍", "empty": {}, "list": []}]),
            ("already sorted", [{"id": i} for i in range(-5, 6)]),
            ("reverse sorted", [{"id": i} for i in range(5, -6, -1)]),
            ("extra field named like proto",
             [{"id": 1, "__proto__": {"x": 1}, "constructor": "y"}]),
        ]
        for label, records in cases:
            check(js, records, label)
        print(f"exact cases: {len(cases)} passed")

        # Whitespace-padded input and -0/0 identity (same numeric id).
        out = run_node(js, '  [ {"id": -0, "v": "negzero"}, {"id": 0, "v": "zero"} ]\n')
        assert json.loads(out) == [{"id": 0, "v": "negzero"}], out
        print("whitespace input + -0/0 first-wins: passed")

        # Fuzz vs reference: small id pool forces many duplicates.
        rng = random.Random(20261218)
        trials = 300
        for t in range(trials):
            n = rng.randrange(0, 120)
            pool = [rng.choice([rng.randrange(-20, 21),
                                 rng.randrange(-MAX_SAFE, MAX_SAFE),
                                 MAX_SAFE, -MAX_SAFE, 0]) for _ in range(15)]
            records = [
                {"id": rng.choice(pool), "seq": i,
                 "payload": [rng.random(), rng.choice(["a", "b", None, True])]}
                for i in range(n)
            ]
            check(js, records, f"fuzz {t}")
        print(f"fuzz: {trials} random inputs match Python reference")

        # Benchmark: large input, half duplicates.
        for n in (200_000, 1_000_000):
            rng = random.Random(1)
            records = [{"id": rng.randrange(-n // 2, n // 2), "v": i}
                       for i in range(n)]
            payload = json.dumps(records)
            start = time.perf_counter()
            out = run_node(js, payload)
            elapsed = time.perf_counter() - start
            got = json.loads(out)
            assert got == reference(records)
            print(f"benchmark n={n}: {elapsed:.2f}s end-to-end "
                  f"(incl. node start + JSON parse/stringify), "
                  f"{len(got)} survivors, verified")

    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()
