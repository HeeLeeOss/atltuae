# Lower bounds for van der Waerden numbers

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** certificate search over colourings of integers.
**Instances:** 22 tasks, from `instances.tsv`: 6 calibration (exact values), 16 open (best published
lower bounds). One more row, `W-2-4`, is the shipped example and has no task. One task per instance.

## Statement

In our words: for r colours and a length k, W(r, k) is the smallest N such that however the
integers 1 to N are coloured with r colours, some k of them in arithmetic progression
(a, a+d, ..., a+(k-1)d with d >= 1) all get the same colour. A colouring of 1..n with no such
progression shows W(r, k) >= n + 1.

> "$W(r,k)$ is the smallest number $n$ such that if the integers $1$ to $n$ are colored with $r$
> colors, there must be a monochromatic arithmetic progression of length $k$."

| Field | Value |
|---|---|
| Quotation from | Leaps in Bounds, family "Van der Waerden numbers", <https://leapsinbounds.org/data/families.json> |
| Licence | MIT (<https://raw.githubusercontent.com/daniel-munro/leaps-in-bounds/main/LICENSE>) |
| Also stated in | "Polychromatic blocks and explicit lower bounds for multicolour van der Waerden numbers", arXiv 2610.32000 (22 Oct 2026), CC BY 4.0, same argument order. The standard table, arXiv 1603.03301 v7 (CC BY 4.0), writes W(k, r), length first: do not mix the two orders |
| Retrieved | 2026-12-24 |

## What the checker decides

A result file gives `n` and a colouring of 1..n with `colours` colours. `check.py` tries every
difference d and every start a and passes only if no progression of `ap-length` terms is
monochromatic. A pass proves W(colours, ap-length) >= n + 1. The PASS line compares n + 1 with the
value in `instances.tsv` (read from the default branch's copy, never from the result file):
`IMPROVES` (open instances only), `MATCHES` or `REACHES`; a valid file short of it is `VALID-BELOW`, which is not a pass.

## Instances and their status (all read 2026-12-24; re-check on the day of admission)

- **Calibration, exact:** W(2,3) = 9, W(2,4) = 35 (the example, no task), W(2,5) = 178, W(2,6) = 1132, W(3,3) = 27,
  W(3,4) = 293, W(4,3) = 76 (arXiv 1603.03301: "Only seven nontrivial van der Waerden numbers are
  known exactly."). A task MATCHES by finding a colouring of length one less, from scratch.
- **Open, best published lower bounds** (W >= the value in `instances.tsv`): (2,7) 3,704;
  (2,8) 11,496; (3,5) 2,174; (4,4) 1,049; (5,3) 171; (6,3) 226; (2,9) 41,266; (3,6) 11,192;
  (2,10) 103,475, from arXiv 1603.03301 Table 1, Wikipedia and Leaps in Bounds, which agree.
  Most have stood since 1979 to 2009. A 2026 preprint (arXiv 2611.22205) reports trying (4,4) at
  n = 1049 without finding a colouring.
- **Open, moved in December 2026 (Leaps in Bounds):** W(7,3) >= 347, W(8,3) >= 568,
  W(9,3) >= 791, W(10,3) >= 951, W(3,7) >= 70,436, W(4,6) >= 255,608 (sources disagree; the newest
  is used), W(6,5) >= 115,264. These recently moved and may move again.

The working agent is not told any instance is unsolved beyond what this record says.

## Result file

File name: `W-<r>-<k>.txt`, in `work/W-<r>-<k>/results/`.

```
problem: vdw-lower-bounds
colours: 2
ap-length: 4
n: 34

1010001110100100011101001000111010
```

The body is `n` digits; digit i is the colour of the integer i (colours 0..r-1); spaces and line
breaks in the body are ignored. Printable ASCII only. **Limits:** 2 to 10 colours; `ap-length`
3 to 64; n up to 1,000,000; (n-1)/(k-1) x r x (k-1) x n at most 5 x 10^11 bit operations (about
10 seconds); file up to 8 MiB. Anything past a limit is `ERROR`, never a verdict.

## Checker

`python -I -B check.py <file>`, one line, exit code:

| Exit | Line |
|---|---|
| 0 | `PASS vdw-lower-bounds W-<r>-<k> IMPROVES <old> -> <new>`, `... MATCHES <value>` or `... REACHES <value> (this file: <new>)` |
| 3 | `VALID-BELOW vdw-lower-bounds W-<r>-<k> <value> (this file: <new>)`: true, short of the record, not a pass |
| 1 | `FAIL vdw-lower-bounds <reason>` (names a monochromatic progression) |
| 2 | `ERROR vdw-lower-bounds <reason>` (never echoes the file's contents) |

Tests: `python -I -B problems/vdw-lower-bounds/test_check.py`.

## Working rules

As `docs/problem-batch.md`: write only under `work/<instance>/`; never edit this file,
`instances.tsv`, `check.py`, `test_check.py` or `examples/`.
