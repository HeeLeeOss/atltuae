# Fewer multiplications for small matrix products

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** algebraic identity; a certificate is a tensor decomposition checked exactly.
**Expected length:** days, without end. Reproducing known ranks for formats up to 4 x 4 x 4 is
hours of search; improving any is believed hard.

## Statement (verbatim)

> QUOTE PENDING. The owner pastes the exact sentences that define the rank of the matrix
> multiplication tensor <n, m, p> (equivalently, the least number of multiplications in a bilinear
> algorithm for an n x m times m x p product) from the source below, at admission. Nobody else
> writes this section, and the working agent never edits it.

| Field | Value |
|---|---|
| Source | The catalogue of fast matrix multiplication schemes, <https://fmm.univ-lille.fr/> (the owner's notes say it is being rebuilt); background at <https://en.wikipedia.org/wiki/Matrix_multiplication_algorithm> |
| Licence | Catalogue: **licence to confirm**. Wikipedia: CC BY-SA 4.0, not on the MIT import list, so **to confirm**. |
| Retrieved | pending |

## What the checker decides (our wording, MIT)

A result file gives R products. Product r multiplies a linear combination of the entries of A
(coefficients U_r) by a linear combination of the entries of B (coefficients V_r); each entry of
C is a linear combination of the products (coefficients W_r). `check.py` expands
sum_r U_r (x) V_r (x) W_r exactly, over the rationals or over the integers mod 2, and passes only
if it equals the matrix multiplication tensor entry by entry. A pass proves the rank of <n, m, p>
over that field is at most R. Nothing about lower bounds is claimed.

## Instances and what counts as progress

One file per format and field, at `work/results/<n>x<m>x<p>-<Q|GF2>.txt`, with n <= m <= p up to
6 (the checker accepts up to 16). Progress is a passing file with fewer products than the one on
the default branch. Integer coefficients are preferred to fractions, and a Q result is worth
more than a GF2 one (a Q scheme with integer coefficients also works mod 2; a GF2 scheme need not work over Q).
Suggested queue: <2,2,3>, <2,3,3>, <3,3,3>, <2,2,4>, <2,3,4>, <3,3,4>, <2,4,4>, <3,4,4>,
<4,4,4>, then <2,2,5> up to <5,5,5>.

## Reference values (all to confirm)

Recalled and **not confirmed**: <2,2,2> has rank 7 (the classical seven-product scheme of 1969 is the known-good example;
7 is optimal); <3,3,3> has a scheme with 23 products; <4,4,4> has one with 49 over the rationals
and fewer over GF2 and over the complex numbers, reported in 2022 to 2025. The catalogue's
current values are copied here by the owner at admission. The working agent is not told any
format is open.

## Result file

```
problem: matmul-rank
field: Q
n: 2
m: 2
p: 2
rank: 7

1 0 0 1 | 1 0 0 1 | 1 0 0 1
...
```

One product per line: the n*m entries of U, `|`, the m*p entries of V, `|`, the n*p entries of
W, each row-major. Entries are integers or fractions `p/q` over Q; 0 or 1 over GF2. ASCII; up to
8 MiB; at most 50,000,000 non-zero terms in the expansion.

## Checker

`python -I -B check.py <result-file>`: exit 0 and `PASS matmul-rank field=<F> format=<n,m,p>
rank=<R> bound=R(<n,m,p>)<=<R>`; exit 1 and `FAIL matmul-rank <reason>` (names a wrong
coefficient); exit 2 and `ERROR matmul-rank <reason>`. Tests: `python -I -B -m unittest discover -s
problems/matmul-rank` (known good, known bad, 13 tampered variants, the schoolbook scheme for four
formats, and agreement with evaluation on random integer matrices for 60 mutated schemes).

## Working rules

As `docs/problem-batch.md`: write only under `work/`; never edit this file, `check.py`,
`test_check.py` or `examples/`.
