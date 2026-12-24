# Witness graphs for lower bounds on two-colour Ramsey numbers

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** graph certificate search.
**Instances:** 14 tasks, from `instances.tsv`: 5 calibration (exact values), 9 open. One more row,
`R-4-4`, is the shipped example and has no task.

## Statement

In our words: R(s, t) is the least N such that every graph on N vertices has s vertices all joined
to each other or t vertices with no edge among them. A graph on n vertices with neither is a
certificate that R(s, t) >= n + 1.

> "For positive integers s, t the Ramsey number R(s, t) is the least n such that every graph on n
> vertices contains a clique of size s or an independent set of size t"

| Field | Value |
|---|---|
| Quotation from | "Small Ramsey Numbers in Lean", arXiv 2612.04412 v2 (5 Dec 2026), <https://arxiv.org/abs/2612.04412> |
| Licence | CC BY 4.0 (owner to confirm a short quotation is acceptable). MIT alternative: Leaps in Bounds, "Ramsey numbers", <https://leapsinbounds.org> |
| Values from | "Small Ramsey Numbers", Electronic Journal of Combinatorics, Dynamic Survey DS1, revision 18 (24 April 2026), <https://www.combinatorics.org/ojs/index.php/eljc/article/view/DS1>. **No licence stated** (copyright stays with the authors): cited, not quoted, no table copied. Later changes from Leaps in Bounds |
| Retrieved | 2026-12-24 |

## What the checker decides

The graph has no clique of size s and no independent set of size t (exhaustive search). A pass
proves R(s, t) >= vertices + 1; the PASS line compares that with `instances.tsv`: `IMPROVES`
(open instances only), `MATCHES` or `REACHES`; a valid file short of it is `VALID-BELOW`, which is
not a pass.

## Instances and their status (read 2026-12-24)

| Pair | Best lower bound | Upper bound | Status |
|---|---|---|---|
| (3,6), (3,7), (3,8), (3,9), (4,4), (4,5) | 18, 23, 28, 36, 18, 25 | same | exact: calibration ((4,4) is the example, no task) |
| (3,10) | 40 | 41 | open: only a 40-vertex graph would be new |
| (4,6), (4,7), (4,8) | 36, 49, 59 | 40, 58, 79 | open |
| (5,5) | 43 | 46 | open; 43 is conjectured exact, so no larger graph is expected |
| (5,6), (5,7) | 59, 80 | 85, 133 | open |
| (6,6) | 102 | 160 | open |
| (6,7) | 116 | (see the survey) | open; raised from 115 on 19 Dec 2026 (Leaps in Bounds) |

Program-checked witnesses at the current lower bound exist elsewhere for every pair here (Leaps in
Bounds), so the earlier idea that witnesses are missing does not hold; a reproduced witness is
still a test that a search method works.

## Result file

File name: `R-<s>-<t>.txt`, in `work/<that name>/results/`.

```
problem: ramsey-witnesses
s: 4
t: 4
vertices: 17

PzlXWmJpZDeJEJbDgp\EJsWk
```

The body is one graph in graph6 format (no header; padding bits zero). Printable ASCII only.
**Limits:** s and t from 3 to 20; at most 256 vertices; the clique search stops with `ERROR` after
20,000,000 search nodes (about 15 seconds), never with a verdict; file up to 8 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS ramsey-witnesses <instance> IMPROVES <old> ->
<new>` / `MATCHES <value>` / `REACHES <value> (this file: <new>)`; exit 3 and
`VALID-BELOW ramsey-witnesses <instance> <value> (this file: <new>)`, not a pass; exit 1 and `FAIL ...`
(lists the clique or independent set found); exit 2 and `ERROR ...`. Tests:
`python -I -B problems/ramsey-witnesses/test_check.py`.

## Working rules

As `docs/problem-batch.md`: write only under `work/<instance>/`; never edit this file,
`instances.tsv`, `check.py`, `test_check.py` or `examples/`.
