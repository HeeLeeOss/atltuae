# Fewer multiplications for small matrix products

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** algebraic identity; a certificate is a tensor decomposition checked exactly.
**Instances:** 38 tasks, from `instances.tsv`: 11 calibration (settled or reported settled formats),
27 open. One more row, `2x2x2-Z`, is the shipped example and has no task.

## Statement

In our words: a bilinear algorithm multiplies an n x m matrix A by an m x p matrix B using R
products, each a linear combination of A's entries times a linear combination of B's entries, and
writes each entry of the product as a linear combination of those R products. The rank of <n,m,p>
over a field (or over the integers) is the least such R. A scheme with R products is a certificate
that the rank is at most R. The best value differs by field: rational coefficients (Q), integer
coefficients only (Z), and arithmetic mod 2 (GF2).

> "... is the fewest multiplications in a bilinear algorithm that multiplies an $n \times m$
> matrix by an $m \times p$ matrix"

| Field | Value |
|---|---|
| Quotation from | Leaps in Bounds, "Ranks of small matrix multiplication tensors", <https://leapsinbounds.org> (MIT). It defines the rank over the complex numbers; this record works over Q, Z and GF2 instead |
| Also stated in | "The rank of 3x3 matrix multiplication over F2 is 23", arXiv 2610.11823 v3 (19 Oct 2026), CC BY 4.0: "Its rank R_K(<3,3,3>) over a field K is the smallest number of multiplications in a bilinear algorithm over K that computes the product of two 3 x 3 matrices" |
| Values from | Q and Z: <https://github.com/dronperminov/FastMatrixMultiplication/blob/master/docs/ranks.md> (MIT, updated 2026-12-23). GF2: <https://solven.eu/matmulcatalog> (MIT; it calls its values provisional) and the papers named in `instances.tsv` |
| Retrieved | 2026-12-24 |

## What the checker decides

The products in the file expand, in exact arithmetic over the stated field, to exactly the matrix
multiplication tensor. A pass proves the rank over that field is at most the number of products;
the PASS line compares it with `instances.tsv`: `IMPROVES` (open instances only), `MATCHES` or `REACHES`; a valid file short of it is `VALID-BELOW`, which is not a pass. Nothing
about lower bounds is claimed. A Z scheme is also valid over Q and GF2, but each instance is judged
only for its own field.

## Instances and their status (read 2026-12-24)

| Format | Q | Z | GF2 | Status | Task(s) |
|---|---|---|---|---|---|
| 2x2x2, 2x2x3, 2x3x3, 2x2x4, 2x2x5, 2x3x6 | 7, 11, 15, 14, 18, 30 | same | same | exact over every field | calibration, Z (2x2x2 is the example, no task) |
| 2x3x4, 2x3x5, 2x4x4 | 20, 25, 26 | same | same | reported exact (Sept to Nov 2026; registry or preprint, not verified) | calibration, Z |
| 2x4x5 | 32 | 33 | 33 | Q reported exact (Dec 2026); Z and GF2 open | calibration Q; open Z, GF2 |
| 3x3x3 | 23 | 23 | 23 | GF2 and Z reported exact (arXiv 2610.11823, preprint); Q open (lower bound 19) | calibration Z, GF2; open Q |
| 3x3x4, 3x4x4 | 29, 38 | same | same | open | open Q, GF2 |
| 4x4x4 | **48** | 49 | **47** | open | open Q, Z, GF2 |
| 2x5x5, 3x3x5, 3x4x5, 3x5x5, 5x5x5 | 40, 36, 47, 58, 93 | same | same | open | open Q, GF2 |
| 4x4x5 | 61 | 61 | 60 | open | open Q, GF2 |
| 4x5x5 | 76 | 76 | 73 | open; GF2 sources disagree (a paper gives 73, the catalogue 76; 73 is used) | open Q, GF2 |
| 3x3x6 | 40 | 42 | 42 | open | open Q, Z, GF2 |

The rational 48-product scheme for 4x4x4 uses 1/2 and does not work mod 2 (arXiv 2506.13242), so
fractions are not discouraged for Q instances.

## Result file

File name: `<n>x<m>x<p>-<Q|Z|GF2>.txt`, in `work/<that name>/results/`.

```
problem: matmul-rank
field: Z
n: 2
m: 2
p: 2
rank: 7

1 0 0 1 | 1 0 0 1 | 1 0 0 1
...
```

One product per line: the n*m entries of U, `|`, the m*p entries of V, `|`, the n*p entries of W,
each row-major. Q: integers or fractions `p/q`; Z: integers; GF2: 0 or 1. Printable ASCII only.
**Limits:** n, m, p at most 6; at most 400 products; at most 5,000,000 non-zero terms in the
expansion (about 5 seconds, a few MB); file up to 8 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS matmul-rank <instance> IMPROVES <old> -> <new>` /
`MATCHES <value>` / `REACHES <value> (this file: <new>)`; exit 3 and
`VALID-BELOW matmul-rank <instance> <value> (this file: <new>)`, not a pass; exit 1 and `FAIL ...` (names a wrong
coefficient); exit 2 and `ERROR ...`. Tests: `python -I -B problems/matmul-rank/test_check.py`.

## Working rules

As `docs/problem-batch.md`: write only under `work/<instance>/`; never edit this file,
`instances.tsv`, `check.py`, `test_check.py` or `examples/`.
