# Lower bounds for Schur numbers (Erdős problem 483)

**State:** draft, not admitted. The owner admits it by merging `docs/erdos-problems.md` and this
folder. **Kind:** colouring certificate search. **Bound improvement:** a pass on an open instance
raises a published lower bound; it does not settle the problem.
**Instances:** 4 tasks, from `instances.tsv`: 1 calibration (exact), 3 open. One more row, `S-3`, is
the shipped example and has no task.

## Statement

In our words: S(k) is the largest n such that 1..n can be coloured with k colours so that no colour
contains x, y and x + y (x = y allowed). Erdős problem 483 asks how fast f(k) = S(k) + 1 grows, in
particular whether f(k) < c^k for some constant c. A colouring of 1..n with k colours and no such
triple is a certificate that S(k) >= n.

No quotation: erdosproblems.com states no licence for its text, so it is cited, not quoted.

| Field | Value |
|---|---|
| Problem page | T. F. Bloom, Erdős Problem #483, <https://www.erdosproblems.com/483>, page last edited 1 September 2026. It gives f(1..5) = 2, 5, 14, 45, 161 (f(5) by Heule) and, for large k, (380)^(k/5) - O(1) <= f(k) <= (e - 1/6) k! |
| Status | The site shows no statuses since 6 October 2026. The community database (Apache-2.0, cited only) lists 483 as `open`, last updated 2025-08-31. No "recent developments" on the page |
| Values from | Chen, Zhu and Long, "A new lower bound for the sixth Schur number: S(6) >= 537", arXiv 2610.31362 (22 October 2026), Table 1 (S(6) >= 537, S(8) >= 5372); Rowley, arXiv 2107.03560 (S(7) >= 1696); OEIS A030126 (cited, CC BY-SA 4.0, no data copied). An arXiv search on 2026-12-25 found nothing later for S(6), S(7) or S(8) |
| Retrieved | 2026-12-25 |

## What the checker decides

Every pair in every colour class is checked exactly (for each x in a class, the class members y with
y + x also in the class are found as a bit mask). A pass proves S(colours) >= n. The PASS line
compares n with `instances.tsv`: `IMPROVES` (open only), `MATCHES` or `REACHES`; a valid colouring
short of it is `VALID-BELOW`, not a pass.

## Instances and their status (read 2026-12-25)

| Instance | Value in the record | Status | A pass on it would mean |
|---|---|---|---|
| `S-3` | 13 | exact (example, no task) | Nothing new |
| `S-4` | 44 | exact, calibration | Nothing new: reproduces S(4) = 44 |
| `S-6` | 537 | open | `IMPROVES` means S(6) >= 538, one more than the October 2026 bound. **Does not settle problem 483**, which is about growth in k; it is a better value of f(6), a number the page does not list. Through the known recurrences it also raises lower bounds for some larger k (for example S(8) >= 10 S(6) + 2, as Chen, Zhu and Long use) |
| `S-7` | 1696 | open | As above, for S(7) (bound of 2021) |
| `S-8` | 5372 | open | As above, for S(8); the bound of 5372 was itself derived from S(6) >= 537 in October 2026 |

None of these would change the constant 380^(1/5) on the page: that comes from a different
construction. The S(6) bound of October 2026 came from a large computer search; a pure Python search
beating any of these values is not expected.

## Result file

File name: `S-<k>.txt`, in `work/<that name>/results/`.

```
problem: erdos-schur-numbers
colours: 3
n: 13

1221331331221
```

The body is one line of exactly n characters; the i-th is the colour (a digit from 1 to `colours`)
of the integer i. Colours need not all be used. Printable ASCII only. **Limits:** colours from 1 to
9; n at most 12000; file up to 1 MiB. The check takes well under a second at the limit.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS erdos-schur-numbers <instance> ...`; exit 3 and
`VALID-BELOW ...`, not a pass; exit 1 and `FAIL ...` (names x + y = z in one colour); exit 2 and
`ERROR ...`. Tests: `python -I -B problems/erdos-schur-numbers/test_check.py`.

## Working rules

As `docs/problem-batch.md` and `docs/erdos-problems.md`: write only under `work/<instance>/`; never
edit this file, `instances.tsv`, `check.py`, `test_check.py` or `examples/`; claim nothing beyond
the checker's line; contact no one.
