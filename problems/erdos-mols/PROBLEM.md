# Mutually orthogonal Latin squares of small orders (Erdős problem 724)

**State:** draft, not admitted. The owner admits it by merging `docs/erdos-problems.md` and this
folder. **Kind:** design certificate search. **Bound improvement, plus one famous cell:** a pass on
an open instance raises a published lower bound on N(n); none settles the problem.
**Instances:** 4 tasks, from `instances.tsv`: 1 calibration (exact), 3 open. One more row, `MOLS-4`,
is the shipped example and has no task.

## Statement

In our words: a Latin square of order n is an n x n array in which each row and each column holds
each of n symbols once; two are orthogonal when, laid over each other, every ordered pair of symbols
appears once. N(n) is the largest number of pairwise orthogonal Latin squares of order n (the page
writes f(n)). Erdős problem 724 asks whether N(n) grows at least like n^(1/2). A set of k such
squares is a certificate that N(n) >= k.

No quotation: erdosproblems.com states no licence for its text, so it is cited, not quoted.

| Field | Value |
|---|---|
| Problem page | T. F. Bloom, Erdős Problem #724, <https://www.erdosproblems.com/724> |
| Status | The site shows no statuses since 6 October 2026. The community database (Apache-2.0, cited only) lists 724 as `open`, last updated 2025-08-31; a formalisation note there records an AI-assisted Lean proof for one explicit pair of orthogonal Latin squares of order 10 (N(10) >= 2, already known) and claims neither the general question nor all orders |
| Values from | OEIS A001438 (CC BY-SA 4.0, cited only): a(q) = q - 1 for prime powers, a(12) >= 5, a(10) = 2 conjectured by Parker and others. Rosin, "Improved Lower Bounds for Mutually Orthogonal Latin Squares (MOLS) at 33 Orders", arXiv 2611.16299 (December 2026; arXiv's non-exclusive licence, cited only): 2 <= N(10) <= 6, and 4 MOLS of order 22 (the 2024 compilation had 3); order 12 is not among the 33 improved orders |
| Retrieved | 2026-12-25 |

## What the checker decides

Every row and column of every square, and every pair of squares, is checked exactly. A pass proves
N(order) >= squares. The PASS line compares squares with `instances.tsv`: `IMPROVES` (open only),
`MATCHES` or `REACHES`; a valid set with fewer squares is `VALID-BELOW`, not a pass.

## Instances and their status (read 2026-12-25)

| Instance | Value in the record | Status | A pass on it would mean |
|---|---|---|---|
| `MOLS-4` | 3 | exact (example, no task) | Nothing new |
| `MOLS-9` | 8 | exact, calibration | Nothing new: a complete set of order 9 exists from the field of 9 elements |
| `MOLS-10` | 2 | open, all or nothing | `IMPROVES 2 -> 3`: three mutually orthogonal Latin squares of order 10, a long-standing open question. **Would not settle problem 724**, which is about growth in n |
| `MOLS-12` | 5 | open | `IMPROVES` means N(12) >= 6. Does not settle problem 724 |
| `MOLS-22` | 4 | open | `IMPROVES` means N(22) >= 5, one past a value from an unrefereed December 2026 preprint, not rechecked here. Does not settle problem 724 |

Constructions for these orders are an active target of AI-assisted search (Rosin's paper reports
its constructions were found by a language model), so the published values may move again before
the batch runs: re-read them on the day of admission.

## Result file

File name: `MOLS-<n>.txt`, in `work/<that name>/results/`.

```
problem: erdos-mols
order: 4
squares: 3

0 1 2 3
1 0 3 2
...
```

The body is `squares` x `order` lines with no blank lines: the rows of the first square, then of
the second, and so on. Each row is `order` symbols from 0 to order - 1, single spaces. Printable
ASCII only. **Limits:** order 2 to 32; at most 40 squares; file up to 1 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS erdos-mols <instance> ...`; exit 3 and
`VALID-BELOW ...`, not a pass; exit 1 and `FAIL ...` (names a square that is not Latin or two
squares that are not orthogonal); exit 2 and `ERROR ...`. Tests:
`python -I -B problems/erdos-mols/test_check.py`.

## Working rules

As `docs/problem-batch.md` and `docs/erdos-problems.md`: write only under `work/<instance>/`; never
edit this file, `instances.tsv`, `check.py`, `test_check.py` or `examples/`; claim nothing beyond
the checker's line; contact no one.
