# Binary sequences with low autocorrelation

**State:** proposed for the second wave, not admitted. The owner admits it by merging it
(`docs/problem-batch.md`, *Second wave, proposed*).
**Kind:** optimisation with an exact integer objective.
**Instances:** 12 tasks, from `instances.tsv`: 2 calibration (exact values), 10 open. One more row,
`LABS-13`, is the shipped example and has no task.

## Statement

In our words: take a sequence of n terms, each +1 or -1. For each shift k from 1 to n-1, multiply
every term by the one k places later and add up the products; square that sum; the energy E is the
total over all shifts. The aim is the least energy, which is the same as the highest merit factor
n^2 / (2E).

> "A binary sequence $s_0, \dots, s_{N-1} \in \{-1, 1\}$ has energy $E = \sum_{k=1}^{N-1} C_k^2$,
> with $C_k = \sum_{i=0}^{N-1-k} s_i s_{i+k}$."

| Field | Value |
|---|---|
| Quotation from | README of <https://github.com/thearn/binary-autocorrelation> (commit 181bfffa) |
| Licence | MIT, as its README and the repository state |
| Exact values from | "Low Autocorrelation Binary Sequences", arXiv 1512.02475 (arXiv's own licence: cited only), and `data/best-known.json` of the repository above |
| Best known values from | "New Improvements in Solving Large LABS Instances Using Massively Parallelizable Memetic Tabu Search", arXiv 2504.00987 v2, Table 2 (CC BY 4.0), for lengths 99, 107 and 113. For the others the 2004 table of merit factors and the 2018 list of skew-symmetric sequences kept in <https://github.com/borkob/git_labs> (GPL-2.0: values cited, no sequence or code copied), and `best-known.json` |
| Also read | "Branch and bound with dual certificates for low autocorrelation binary sequences", arXiv 2612.40087 (23 Dec 2026), which reports the optimum for lengths 67 to 71 |
| Retrieved | 2026-12-25 |

## What the checker decides

The energy of the sequence is exactly the one claimed. A pass proves that the least energy at that
length is at most `energy`; the PASS line compares it with `instances.tsv` (smaller is better):
`IMPROVES`
(open instances only), `MATCHES` or `REACHES`; a valid file short of it is `VALID-BELOW`, which is
not a pass.

## Instances and their status (read 2026-12-25)

| Length | 83 | 96 | 99 | 101 | 105 | 107 | 113 | 117 | 121 | 122 |
|---|---|---|---|---|---|---|---|---|---|---|
| Least published energy | 377 | 520 | 553 | 578 | 620 | 645 | 736 | 786 | 844 | 885 |

- **Calibration, exact:** length 27, energy 37; length 45, energy 118.
- **There is no single maintained table.** Each value is the least found in the sources above. For
  lengths 83, 96, 101, 105, 117, 121 and 122 it goes back to the 2004 table, and a lower one may be
  published somewhere that was not read. A person checks again before an `IMPROVES` is called new.
- The published sequences for 83, 101, 105, 117 and 121 are skew-symmetric (odd length n = 2m + 1
  with s(m+i) = (-1)^i s(m-i)). That halves the search, and it also means that a sequence
  without the symmetry could be better: at 99, 107 and 113 one was.
- **Left out:** lengths up to 71, which are settled or reported settled; 108, 114, 118 and 119, where
  dropping or adding terms at the ends of a published neighbour already beats the published value
  (checked here on 2026-12-25), so a pass would mean little; and lengths of several hundred, where
  the published values took clusters of graphics processors.

## Result file

File name: `LABS-<n>.txt`, in `work/<that name>/results/`.

```
problem: autocorrelation-sequences
length: 5
energy: 2

00010
```

The body is one line of `length` digits: 0 stands for +1 and 1 for -1. Printable ASCII only.
**Limits:** length 2 to 2,000; file up to 8 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS autocorrelation-sequences <instance> IMPROVES <old> ->
<new>` / `MATCHES <value>` / `REACHES <value> (this file: <new>)`; exit 3 and
`VALID-BELOW autocorrelation-sequences <instance> <value> (this file: <new>)`, not a pass; exit 1 and `FAIL ...`
(gives the true energy); exit 2 and `ERROR ...`. Tests:
`python -I -B problems/autocorrelation-sequences/test_check.py`.

## Working rules

As `docs/problem-batch.md`: write only under `work/<instance>/`; never edit this file,
`instances.tsv`, `check.py`, `test_check.py` or `examples/`.
