# Covering arrays with fewer rows

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** combinatorial design; cells of a published table of upper bounds.
**Instances:** 38 tasks, from `instances.tsv`: 13 calibration (settled cells), 25 open. One more row,
`CA-t2-k4-v3`, is the shipped example and has no task.

## Statement

In our words: a covering array CA(N; t, k, v) is an N x k array over v symbols in which every
choice of t columns shows every one of the v^t possible rows at least once. CAN(t, k, v) is the
least N for which one exists. An array is a certificate that CAN(t, k, v) <= N.

> "A CA_lambda(N, t, k, v) is an array with N rows, k columns and entries from a v-ary alphabet,
> with the defining property that every t-tuple over the alphabet occurs at least lambda times in
> every N x t subarray."
>
> "The covering array number CAN_lambda(t, k, v) is defined as the minimal number N, such that a
> CA_lambda(N, t, k, v) exists."

(This batch uses lambda = 1. Symbols flattened to ASCII; copy from the page when quoting
elsewhere.)

| Field | Value |
|---|---|
| Quotation from | "Determining Covering Array Numbers via Balanced Covering Arrays", arXiv 2510.17596 (20 Oct 2025), <https://arxiv.org/abs/2510.17596> |
| Licence | CC BY 4.0 (owner to confirm a short quotation with citation is acceptable here) |
| Values from | Covering Array Repository, <https://covering-arrays.org>, pages `/ca/uniform/<t>/<v>`. It extends the tables formerly kept at Arizona State University, which are now behind a login. **No licence stated:** values are cited, no array or table is copied. NIST's covering-array tables are not best known and are not used |
| Settled cells from | "On the Structure of Small Strength-2 Covering Arrays", arXiv 1901.03594, Table 2 (CC BY-SA 4.0, cited only), and arXiv 2510.17596 |
| Retrieved | 2026-12-24 |

## What the checker decides

Every choice of `strength` columns shows every tuple. A pass proves CAN(t, k, v) <= rows; the
PASS line compares rows with `instances.tsv`: `IMPROVES` (open instances only), `MATCHES` or `REACHES`; a valid file short of it is `VALID-BELOW`, which is not a pass.

## Instances and their status (read 2026-12-24)

Each instance is a cell (t, k, v) at a breakpoint of the repository's table (the largest k that
the listed N covers).

- **Calibration (settled):** t=2, v=3 with k = 7, 10, 20 (N = 12, 14, 15); t=2, v=4 with
  k = 6, 7 (19, 21); t=2, v=5, k = 7 (29); t=2, v=6, k = 6 (41); t=3, v=2 with k = 16, 20
  (17, 18; the second settled in Oct 2025); t=3, v=3 with k = 6, 14 (33, 45); t=4, v=2 with
  k = 13, 18 (32, 36).
- **Open (no optimality proof found; to confirm for each):** t=2, v=3: k = 21, 29, 46; t=2, v=4:
  9, 12, 24; t=2, v=5: 8, 10, 21; t=2, v=6: 8, 10, 13; t=3, v=2: 23, 30, 44; t=3, v=3: 8, 20, 32;
  t=3, v=4: 8, 12; t=4, v=2: 6, 12, 24; t=4, v=3: 6, 9. The best N for each is in
  `instances.tsv`. The list of settled cells is not complete: a cell called open here may be
  settled in a paper not read.

## Result file

File name: `CA-t<t>-k<k>-v<v>.txt`, in `work/<that name>/results/`.

```
problem: covering-arrays
strength: 2
factors: 4
symbols: 3
rows: 9

0 0 0 0
0 1 1 2
...
```

One row per line, `factors` symbols separated by single spaces. Printable ASCII only.
**Limits:** strength 2 to 6, up to 1,000 columns, 2 to 16 symbols, C(k, t) x rows at most
20,000,000 (a few seconds); file up to 8 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS covering-arrays <instance> IMPROVES <old> ->
<new>` / `MATCHES <value>` / `REACHES <value> (this file: <new>)`; exit 3 and
`VALID-BELOW covering-arrays <instance> <value> (this file: <new>)`, not a pass; exit 1 and `FAIL ...`
(names the columns and a missing tuple); exit 2 and `ERROR ...`. Tests:
`python -I -B problems/covering-arrays/test_check.py`.

## Working rules

As `docs/problem-batch.md`: write only under `work/<instance>/`; never edit this file,
`instances.tsv`, `check.py`, `test_check.py` or `examples/`.
