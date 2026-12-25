# Small tournaments with Schütte's property (Erdős problem 902)

**State:** draft, not admitted. The owner admits it by merging `docs/erdos-problems.md` and this
folder. **Kind:** tournament certificate search. **Bound improvement:** a pass on the open instance
lowers a published upper bound; it does not settle the problem.
**Instances:** 2 tasks, from `instances.tsv`: 1 calibration (exact), 1 open. One more row, `T-2`, is
the shipped example and has no task.

## Statement

In our words: a tournament has property S_k when every set of k vertices is beaten, every member of
it, by some one other vertex. f(k) is the least number of vertices of a tournament with S_k. Erdős
problem 902 asks to estimate f(k); the page gives f(1) = 3, f(2) = 7, f(3) = 19 (Szekeres and
Szekeres) and 2^(k+1) - 1 <= f(k), so f(4) >= 31. A tournament on v vertices with S_k is a
certificate that f(k) <= v.

No quotation: erdosproblems.com states no licence for its text, so it is cited, not quoted.

| Field | Value |
|---|---|
| Problem page | T. F. Bloom, Erdős Problem #902, <https://www.erdosproblems.com/902> |
| Status | The site shows no statuses since 6 October 2026. The community database (Apache-2.0, cited only) lists 902 as `open`, last updated 2025-08-31 |
| Values from | OEIS A362137 (CC BY-SA 4.0, cited only): the Paley tournaments on 67, 331 and 1163 vertices are the smallest known for S_4, S_5, S_6. Jeffries, "Schütte's property for sets of tournaments and an application to dice games", arXiv 2604.08790 (April 2026), which reports, citing Bozóki and Fisher, that P_67 is the smallest S_4 Paley tournament and that the bounds on f(k) have not been improved in 60 years (cited, not quoted) |
| Retrieved | 2026-12-25 |

## What the checker decides

The table must be a tournament (no vertex beats itself; each pair plays exactly once). `check.py`
then checks every set of k vertices: the vertices beating all of a partial set are kept as a bit
mask, and a set whose mask is empty is reported. A pass proves f(k) <= vertices. The PASS line
compares vertices with `instances.tsv` (fewer is better): `IMPROVES` (open only), `MATCHES` or
`REACHES`; a valid tournament with more vertices is `VALID-BELOW`, not a pass. The Paley tournament
on 67 vertices is checked in about 0.1 s on this machine.

## Instances and their status (read 2026-12-25)

| Instance | Value in the record | Status | A pass on it would mean |
|---|---|---|---|
| `T-2` | 7 | exact (example, no task) | Nothing new |
| `T-3` | 19 | exact, calibration | Nothing new: reproduces f(3) = 19 |
| `T-4` | 67 | open | `IMPROVES 67 -> 66` (or fewer) would be an S_4 tournament smaller than any reported, so f(4) <= 66. **Does not settle problem 902**, which asks for the growth of f(k); it would give f(4) <= 66. The page's general lower bound is 31 (2^(k+1) - 1); a better lower bound for f(4) is reported (Graham and Spencer, 1971, per a review, f(4) > 47) but no source stating it was opened here |

S_5 is not offered: checking every 5-set of a tournament near 331 vertices is far beyond this
checker's limits.

## Result file

File name: `T-<k>.txt`, in `work/<that name>/results/`.

```
problem: erdos-schutte-tournaments
k: 2
vertices: 7

0110100
0011010
...
```

Row i, column j is `1` when i beats j and `0` otherwise; one row per line, no spaces. Printable
ASCII only. **Limits:** k from 1 to 4; vertices more than k and at most 100; file up to 1 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS erdos-schutte-tournaments <instance> ...`; exit 3
and `VALID-BELOW ...`, not a pass; exit 1 and `FAIL ...` (names k vertices that no vertex beats
all of); exit 2 and `ERROR ...`. Tests: `python -I -B problems/erdos-schutte-tournaments/test_check.py`.

## Working rules

As `docs/problem-batch.md` and `docs/erdos-problems.md`: write only under `work/<instance>/`; never
edit this file, `instances.tsv`, `check.py`, `test_check.py` or `examples/`; claim nothing beyond
the checker's line; contact no one.
