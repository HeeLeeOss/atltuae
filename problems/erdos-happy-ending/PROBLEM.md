# Point sets with no convex k-gon (Erdős problem 107, the "happy ending" problem)

**State:** draft, not admitted. The owner admits it by merging `docs/erdos-problems.md` and this
folder. **Kind:** point-set certificate search. **All or nothing:** a pass on an open instance would
answer a famous question; nothing short of that is progress (see below).
**Instances:** 3 tasks, from `instances.tsv`: 1 calibration (exact), 2 open. One more row, `ES-5`,
is the shipped example and has no task.

## Statement

In our words: f(k) is the least number such that any f(k) points in the plane, no three on a line,
include k points that are the vertices of a convex k-gon. Erdős and Szekeres showed
2^(k-2) + 1 <= f(k) and conjectured equality. A set of N points, no three on a line, with no k of
them in convex position, is a certificate that f(k) >= N + 1.

No quotation: erdosproblems.com states no licence for its text, so it is cited, not quoted.

| Field | Value |
|---|---|
| Problem page | T. F. Bloom, Erdős Problem #107, <https://www.erdosproblems.com/107>, the live page read on 2026-12-25 said it was last edited 24 December 2026 |
| Status | The site no longer shows statuses (blog post "Changes", 6 October 2026). The community database (<https://github.com/teorth/erdosproblems>, `data/problems.yaml`, Apache-2.0, cited only) lists 107 as `falsifiable`, last updated 2025-08-31. The page's "recent developments" link one 2026 paper, arXiv 2612.37321, claiming f(n) <= n^O(1) 2^n, an upper bound that does not settle the question |
| Values from | The page (the bounds 2^(n-2)+1 <= f(n), and f(5) = 9 due to Turán and Makai); f(6) = 17 (Szekeres and Peters 2006, a computer search) as reported in the body of Heule and Scheucher, "Happy Ending: An Empty Hexagon in Every Set of 30 Points", arXiv 2403.00737 (cited, not quoted) |
| Retrieved | 2026-12-25 |

## What the checker decides

The file gives `points` integer points and `k`. `check.py` checks every triple for collinearity
(two equal points count as collinear), then searches exhaustively for k points in convex position:
for each point as the lowest vertex, it follows every chain of left turns through the points above
it in angular order. Integer arithmetic only. A pass proves f(k) >= points + 1. The PASS line
compares points + 1 with the value in `instances.tsv`: `IMPROVES` (open only), `MATCHES` or
`REACHES`; a valid set short of it is `VALID-BELOW`, which is not a pass.

## Instances and their status (read 2026-12-25)

| Instance | Value in the record | Status | A pass on it would mean |
|---|---|---|---|
| `ES-5` | 9 | exact (example, no task) | Nothing new: 8 points with no convex pentagon |
| `ES-6` | 17 | exact, calibration | Nothing new: 16 points with no convex hexagon reproduce a known set |
| `ES-7` | 33 | open, all or nothing | `IMPROVES 33 -> 34` would mean 33 points with no convex 7-gon, so f(7) >= 34 > 2^5 + 1: **the Erdős–Szekeres conjecture as stated in problem 107 would be false**. A set of 32 or fewer points is `VALID-BELOW`, and is not progress of any kind |
| `ES-8` | 65 | open, all or nothing | As for `ES-7`, with 65 points and no convex 8-gon |

The conjecture is widely believed; f(6) = 17 needed an exhaustive computer search, and no search for
k = 7 is known to have finished. **No result here is expected.** These are the famous all-or-nothing
instances the owner asked to include only if marked: they are.

## Result file

File name: `ES-<k>.txt`, in `work/<that name>/results/`.

```
problem: erdos-happy-ending
k: 5
points: 8

2 46
54 9
...
```

One point per line: two decimal integers, one space, no plus sign, no leading zeros, no `-0`.
Printable ASCII only. **Limits:** k from 4 to 12; at most 80 points; each coordinate at most 10^9
in absolute value; file up to 1 MiB. The full search on 80 points takes well under a second.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS erdos-happy-ending <instance> IMPROVES <old> ->
<new>` / `MATCHES <value>` / `REACHES <value> (this file: <new>)`; exit 3 and `VALID-BELOW ...`,
not a pass; exit 1 and `FAIL ...` (names the collinear triple or the convex k-gon); exit 2 and
`ERROR ...`. Tests: `python -I -B problems/erdos-happy-ending/test_check.py`.

## Working rules

As `docs/problem-batch.md` and `docs/erdos-problems.md`: write only under `work/<instance>/`; never
edit this file, `instances.tsv`, `check.py`, `test_check.py` or `examples/`; claim nothing beyond
the checker's line; contact no one.
