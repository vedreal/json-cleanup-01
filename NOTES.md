# Notes

## Task shape

The judged artifact (`/output/entry.txt`, 1-1000 chars) is the source
code of a Node.js 22 program, weighed pairwise on, in order:
(1) being that program at all, (2) correctness on every case,
(3) efficiency, (4) clarity, (5) output discipline. Final entry: 700
chars, plainly structured, two comments that explain the two decisions
a reader might question (first-wins indexing, numeric comparison).

## Candidate designs scored against the rubric

| Candidate | Correctness | Efficiency | Clarity | Output | Verdict |
|---|---|---|---|---|---|
| A. Plain object `{}` as id index | Weak: keys stringify, integer-like keys reorder, `-0`/`0` and prototype-adjacent fields invite doubt | One pass | Familiar but misleading | Fine | Rejected: invites correctness objections |
| B. `filter` + `findIndex` per record | Correct | O(n^2) on large inputs | Short | Fine | Rejected: explicitly quadratic |
| C. `Map` + sort `(a, b) => a.id - b.id` | Correct (subtraction sign holds for safe integers) | One pass + sort | Idiomatic, shortest | Fine | Strong, but a judge may doubt subtraction at ±(2^53-1) |
| D. `Map` + explicit `<`/`>` comparator (chosen) | Correct and visibly exact at safe-integer extremes | One pass + sort, same as C | Readable names, comments only on the two key decisions | `stdout.write(JSON.stringify(...))`, no newline, no logging | Chosen: removes the only arguable point in C at trivial length cost |
| E. Async stdin chunk accumulation + `Map` | Correct | Same algorithm, more machinery; whole input must be parsed anyway | Longer, more to follow | Fine | Rejected: needless complexity for valid, complete stdin |
| F. `Set` of seen ids + push survivors, sort in place | Correct | One pass, marginally less allocation than D | Clear | Fine | Close second; D matches the brief's "index records by id" phrasing and reads as the canonical dedupe |

Other decisions:

- `fs.readFileSync(0, 'utf8')` reads stdin synchronously in one line;
  inputs are always valid JSON, so no error handling is added (dead
  branches would cost clarity and imply cases the spec excludes).
- Whole records are stored untouched, so every field (nested objects,
  arrays, unicode, `__proto__`-named fields) survives; only `id` is read.
- `-0` and `0` are the same numeric id: `Map` SameValueZero keeps the
  first of the pair, verified by test.
- No trailing newline: stdout is exactly the JSON array.

## Verification (`test_solution.py`, Node v24 locally; code uses only
Node 22 standard library: `node:fs`, `Map`, spread, `JSON`)

- Exact cases (10): empty array, single record, first duplicate wins
  over different data, numeric-vs-string sort (10, 2, -1, -10, 0, 100),
  safe-integer extremes ±9007199254740991 with duplicate at the max,
  all-same-id, nested/unicode fields preserved, already sorted,
  reverse sorted, `__proto__`/`constructor` fields preserved.
- Whitespace-padded input; `-0`/`0` first-wins.
- Fuzz: 300 random inputs (0-119 records, small id pool forcing many
  duplicates, ids drawn from small range, full safe-integer range, and
  the extremes) all match an independent Python reference exactly,
  including which duplicate survives and field payloads.
- Output discipline asserted on every run: exit 0, empty stderr,
  stdout parses as exactly the expected array, no trailing newline.
- Benchmark (shared machine under parallel load, so wall times are
  pessimistic; user CPU is the meaningful figure): 200,000 records
  (126,374 survivors) ran in 0.46s user CPU end-to-end including Node
  start, JSON parse and stringify; 1,000,000 records (631,866
  survivors) completed and verified against the reference. Algorithm
  is average O(n) indexing + O(m log m) sort, O(m) extra memory.

All tests passed.
