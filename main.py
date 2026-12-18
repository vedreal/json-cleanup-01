#!/usr/bin/env python3
"""JSON Cleanup Sprint entry.

Writes the entry text to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).
The entry is the source code of a Node.js 22 program (standard library only)
that reads a JSON array of objects from stdin, keeps the first record for
each id with every field preserved, sorts the survivors by ascending
numeric id, and writes exactly the resulting JSON array to stdout.

Gate: /output/entry.txt is UTF-8 text of 1 to 1000 characters, not only
white space. The judge weighs the text alone: correctness on every case
first, then efficiency, then clarity, then output discipline.
"""

import os

ENTRY = """const fs = require('node:fs');

const records = JSON.parse(fs.readFileSync(0, 'utf8'));

// One pass over the input, indexing by id in a Map: keep the first
// record seen for each id, whole and untouched, and drop every later
// duplicate. Average O(n) for this pass; sorting is O(m log m).
const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) {
    firstById.set(record.id, record);
  }
}

// Sort by id as a number, never as a string, so negative ids and
// large safe integers order correctly.
const cleanedRecords = [...firstById.values()].sort((a, b) =>
  a.id < b.id ? -1 : a.id > b.id ? 1 : 0
);

process.stdout.write(JSON.stringify(cleanedRecords));
"""


def output_path():
    """Where the entry goes: $MAKEFUN_OUTPUT_DIR/entry.txt, else /output."""
    base = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(base, "entry.txt")


def main():
    entry = ENTRY
    assert 1 <= len(entry) <= 1000, f"entry is {len(entry)} chars, gate is 1-1000"
    assert entry.strip(), "entry must not be only whitespace"
    entry.encode("utf-8")  # must be valid UTF-8
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(entry)
    print(f"wrote {len(entry)} chars to {path}")


if __name__ == "__main__":
    main()
