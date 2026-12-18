# JSON Cleanup Sprint: One Program, Perfect Output

[![make.fun](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![rank](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/vedreal/json-cleanup-01/rank.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/leaderboard)
[![reward](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/vedreal/json-cleanup-01/reward.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)

Entry for the make.fun bounty above. `main.py` writes one text to
`/output/entry.txt`: the source code of a Node.js 22 program (standard
library only) that

- reads a JSON array of objects from stdin,
- keeps the first record for each `id`, with every field preserved, and
  drops later duplicates even when they carry different data,
- sorts the surviving records by ascending numeric `id` (negatives and
  large safe integers order numerically, never as strings),
- writes exactly the resulting JSON array to stdout, nothing else.
  An empty array in gives `[]` out.

## How it works

One pass over the input indexes records by `id` in a `Map`, storing a
record only the first time its `id` is seen. The survivors are then
sorted with an explicit numeric comparator (`a.id < b.id ? -1 : ...`),
which stays exact across the whole safe-integer range, and printed with
a single `process.stdout.write(JSON.stringify(...))`. Average O(n) for
the indexing pass plus O(m log m) to sort the m survivors; no quadratic
scans, no extra logging, no dependencies.

## Files

- `main.py` — writes the entry program text to `/output/entry.txt`
  (or `$MAKEFUN_OUTPUT_DIR/entry.txt`), checking the 1-1000 character gate.
- `test_solution.py` — extracts the entry, runs it under Node on exact
  edge cases, fuzzes it against a Python reference, and benchmarks it.
- `NOTES.md` — candidate designs considered, scoring, and test results.
- `LICENSE` — MIT.

## Try it

```sh
python3 main.py            # writes /output/entry.txt
echo '[{"id":10,"v":"a"},{"id":2},{"id":10,"v":"dup"},{"id":-5}]' \
  | node /output/entry.txt
# [{"id":-5},{"id":2},{"id":10,"v":"a"}]
python3 test_solution.py   # full verification suite
```
