# Small uniform hypergraphs without Property B (Erdős problem 901)

**State:** draft, not admitted. The owner admits it by merging `docs/erdos-problems.md` and this
folder. **Kind:** hypergraph certificate search. **Bound improvement:** a pass on an open instance
lowers a published upper bound; it does not settle the problem.
**Instances:** 4 tasks, from `instances.tsv`: 1 calibration (exact), 3 open. One more row, `B-3`
(the Fano plane), is the shipped example and has no task.

## Statement

In our words: an n-uniform hypergraph has Property B when its vertices can be coloured with two
colours so that every edge gets both colours. m(n) is the least number of edges of an n-uniform
hypergraph without Property B. Erdős problem 901 asks to estimate m(n); the page gives m(2) = 3,
m(3) = 7, m(4) = 23 and the asymptotic bounds. A hypergraph with E edges and no such colouring is a
certificate that m(n) <= E.

No quotation: erdosproblems.com states no licence for its text, so it is cited, not quoted.

| Field | Value |
|---|---|
| Problem page | T. F. Bloom, Erdős Problem #901, <https://www.erdosproblems.com/901>, page last edited 28 December 2025 |
| Status | The site shows no statuses since 6 October 2026. The community database (Apache-2.0, cited only) lists 901 as `open`, last updated 2025-08-31 |
| Values from | Aglave, Amarnath, Shannigrahi and Singh, "Improved bounds for uniform hypergraphs without property B", Australasian J. Combin. 76(1) (2020) 73-86, Table 1, <https://ajc.maths.uq.edu.au/pdf/76/ajc_v76_p073.pdf>, CC BY 4.0 (cited, not quoted): m(5) <= 51, m(6) <= 147, m(7) <= 421. OEIS A392185 (January 2026; CC BY-SA 4.0, cited only): 29 <= m(5) <= 51. An arXiv search on 2026-12-25 found a 2024 paper on lower bounds for small n and no later upper bound |
| Retrieved | 2026-12-25 |

## What the checker decides

The edges must be distinct sets of exactly n vertices. `check.py` then searches all two-colourings
depth-first (the first vertex fixed, since swapping colours maps proper colourings to proper
colourings; a branch is cut only when an edge is already one colour throughout, and the last vertex
of an edge whose other vertices share a colour is forced to the other colour). The search is
exhaustive; if it would pass 1,000,000 nodes it stops with `ERROR`, never a verdict. A pass proves
m(n) <= edges. The PASS line compares edges with `instances.tsv` (fewer is better): `IMPROVES` (open
only), `MATCHES` or `REACHES`; a valid hypergraph with more edges is `VALID-BELOW`, not a pass.

Measured on this machine (2026-12-25), on the published constructions rebuilt from the paper's
description: m(5) <= 51 on 17 vertices, 287 nodes; m(6) <= 147 on 21 vertices, 3,423 nodes,
0.1 s; m(7) <= 421 on 31 vertices, 108,287 nodes, about 11 s. No file tried reached the node limit; at the rate measured on `B-7`
(about 10,000 nodes a second) it would take about 100 seconds, inside `verify_all.py`'s default
300 seconds, and the file then gets `ERROR`. An `ERROR` there is not a verdict either way.
Running out of the node budget always ends as `ERROR`, never `PASS`.

**The 64-vertex limit may exclude a real improvement.** The vertex count of the published
421-edge construction for m(7) was not established from the paper (the file rebuilt here has 31
vertices); a better hypergraph needing more than 64 vertices would be refused as `ERROR`.

## Instances and their status (read 2026-12-25)

| Instance | Value in the record | Status | A pass on it would mean |
|---|---|---|---|
| `B-3` | 7 | exact (example, no task) | Nothing new |
| `B-4` | 23 | exact, calibration | Nothing new: reproduces m(4) = 23 |
| `B-5` | 51 | open | `IMPROVES 51 -> 50` (or fewer) would lower the best published upper bound on m(5), the smallest unknown value (51 comes from an Abbott–Hanson construction, as the paper describes). **Does not settle problem 901**, which asks for the growth of m(n) |
| `B-6` | 147 | open | As above, for m(6) |
| `B-7` | 421 | open | As above, for m(7) |

## Result file

File name: `B-<n>.txt`, in `work/<that name>/results/`.

```
problem: erdos-property-b
uniformity: 3
vertices: 7
edges: 7

0 1 3
1 2 4
...
```

One edge per line: `uniformity` vertex numbers, increasing, single spaces, each below `vertices`;
no edge twice. Printable ASCII only. **Limits:** uniformity 2 to 9; at most 64 vertices; at most
500 edges; at most 1,000,000 search nodes; file up to 1 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS erdos-property-b <instance> ...`; exit 3 and
`VALID-BELOW ...`, not a pass; exit 1 and `FAIL ...` (gives a proper two-colouring); exit 2 and
`ERROR ...`. Tests: `python -I -B problems/erdos-property-b/test_check.py`.

## Working rules

As `docs/problem-batch.md` and `docs/erdos-problems.md`: write only under `work/<instance>/`; never
edit this file, `instances.tsv`, `check.py`, `test_check.py` or `examples/`; claim nothing beyond
the checker's line; contact no one.
