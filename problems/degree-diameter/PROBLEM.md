# Larger graphs of given degree and diameter

**State:** proposed for the second wave, not admitted. The owner admits it by merging it
(`docs/problem-batch.md`, *Second wave, proposed*).
**Kind:** graph certificate.
**Instances:** 12 tasks, from `instances.tsv`: 2 calibration (exact values), 10 open. One more row,
`DD-3-2`, is the shipped example and has no task.

## Statement

In our words: take a simple graph in which no vertex has more than d neighbours and any two
vertices are joined by a path of at most k edges. N(d, k) is the most vertices such a graph can
have. A graph is a certificate that N(d, k) is at least its number of vertices.

> "$N(d,k)$ is the largest possible number of vertices in a graph of maximum degree $d$ and
> diameter at most $k$."

| Field | Value |
|---|---|
| Quotation from | Leaps in Bounds, "Degree-diameter problem", <https://leapsinbounds.org/families/degree-diameter/> |
| Licence | MIT (<https://github.com/daniel-munro/leaps-in-bounds/blob/main/LICENSE>) |
| Values from | Leaps in Bounds (above) and the table at <https://web.mat.upc.edu/francesc.comellas/delta-d/table_degree_diameter.html>, which agree on every instance here. **The table's page states no licence** (an older snapshot of it is deposited under CC BY 4.0, <https://doi.org/10.17632/d75dzbjd4k>): orders are cited, no adjacency list is copied |
| Retrieved | 2026-12-25 |

## What the checker decides

No vertex has degree above `degree`, and every two vertices are within `diameter` steps (the set
within reach of every vertex is computed exactly). A pass proves N(d, k) >= vertices; the PASS line
compares the number of vertices with `instances.tsv`: `IMPROVES`
(open instances only), `MATCHES` or `REACHES`; a valid file short of it is `VALID-BELOW`, which is
not a pass.

## Instances and their status (read 2026-12-25)

- **Calibration, exact:** N(3,3) = 20, N(5,2) = 24.
- **Open** (degree, diameter: largest published order, upper bound): (3,5): 70, 84; (3,6): 132, 182;
  (3,7): 208, 376; (4,3): 41, 50; (4,4): 104, 156; (5,3): 76, 104; (5,4): 252, 420; (6,3): 126, 185;
  (7,3): 184, 300; (11,2): 108, 119.
- Many entries of these tables moved during 2026. Wikipedia's table (dated 14 October 2026) is
  behind both sources at (7,3) and (11,2).
- **Left out:** cells where the two sources disagree, such as (3,9) and (8,3); cells with
  thousands of vertices, where the published graphs come from algebraic constructions; and settled
  cells beyond the two above.
- One vertex more than the published order is a large step in the small cells: (4,3) has stood at
  41 since 1992 by Wikipedia's citation. A smaller graph that meets the degree and diameter is
  kept as `VALID-BELOW`.

## Result file

File name: `DD-<d>-<k>.txt`, in `work/<that name>/results/`.

```
problem: degree-diameter
degree: 3
diameter: 2
vertices: 5
edges: 5

0 1
1 2
2 3
3 4
0 4
```

One edge `u v` per line, 0 <= u < v < vertices, no edge twice, in any order. Printable ASCII only.
**Limits:** degree 3 to 20, diameter 2 to 10, up to 5,000 vertices; file up to 8 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS degree-diameter <instance> IMPROVES <old> ->
<new>` / `MATCHES <value>` / `REACHES <value> (this file: <new>)`; exit 3 and
`VALID-BELOW degree-diameter <instance> <value> (this file: <new>)`, not a pass; exit 1 and `FAIL ...`
(names a vertex of too high degree, or two vertices too far apart); exit 2 and `ERROR ...`. Tests:
`python -I -B problems/degree-diameter/test_check.py`.

## Working rules

As `docs/problem-batch.md`: write only under `work/<instance>/`; never edit this file,
`instances.tsv`, `check.py`, `test_check.py` or `examples/`.
