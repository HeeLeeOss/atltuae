# Covering designs with fewer blocks

**State:** proposed for the second wave, not admitted. The owner admits it by merging it
(`docs/problem-batch.md`, *Second wave, proposed*).
**Kind:** combinatorial design; cells of a published table of upper bounds.
**Instances:** 12 tasks, from `instances.tsv`: 2 calibration (exact values), 10 open. One more row,
`C-7-3-2`, is the shipped example and has no task.

## Statement

In our words: from v points choose blocks of k points each so that every set of t points lies
together in at least one block. C(v, k, t) is the least number of blocks that can do it. A list of
blocks is a certificate that C(v, k, t) is at most its length.

> "$C(v,k,t)$ is the fewest $k$-element subsets, called blocks, of a $v$-element set such that
> every $t$-element subset lies in at least one block: a $(v,k,t)$ covering design."

| Field | Value |
|---|---|
| Quotation from | Leaps in Bounds, "Covering designs", <https://leapsinbounds.org/families/covering-design/> |
| Licence | MIT (<https://github.com/daniel-munro/leaps-in-bounds/blob/main/LICENSE>) |
| Values from | Leaps in Bounds (above) and "La Jolla Coverings Repository", D. M. Gordon, `coverdata.json`, <https://zenodo.org/records/24119701> (10 Nov 2026, CC BY 4.0), which agree on every instance here. Sizes are cited, no covering is copied |
| Retrieved | 2026-12-25 |

## What the checker decides

Every block has k different points, and every set of t points lies in some block. A pass proves
C(v, k, t) <= blocks; the PASS line compares the number of blocks with `instances.tsv` (smaller is
better): `IMPROVES`
(open instances only), `MATCHES` or `REACHES`; a valid file short of it is `VALID-BELOW`, which is
not a pass.

## Instances and their status (read 2026-12-25)

- **Calibration, exact:** C(9,5,3) = 12, C(11,5,3) = 20.
- **Open** (v, k, t: fewest published blocks, lower bound): (14,5,3): 43, 37; (16,6,3): 38, 35;
  (13,6,4): 66, 63; (14,7,4): 44, 40; (15,6,4): 117, 93; (15,7,4): 57, 52; (16,7,4): 76, 69;
  (14,8,5): 55, 49; (15,8,5): 89, 75; (16,8,5): 115, 104.
- The La Jolla repository is frozen: its author says no further updates are planned. Later values
  are in Leaps in Bounds, which has already passed it at (15,7,5) and (16,7,5).
- By that repository's history the ten open values were last improved between 1996 and 2006, and
  its README counts more than one hundred contributors, so an improvement is hard.
- **Left out:** cells where the published value and the lower bound differ by one, and cells of
  several hundred blocks.

## Result file

File name: `C-<v>-<k>-<t>.txt`, in `work/<that name>/results/`.

```
problem: covering-designs
points: 4
block-size: 3
strength: 2
blocks: 3

1 2 3
1 2 4
1 3 4
```

One block per line: `block-size` points from 1 to `points`, in increasing order, separated by single
spaces. Printable ASCII only. **Limits:** up to 99 points; at most 1,000,000 sets of t points, and
blocks x C(k, t) at most 20,000,000 (a few seconds); file up to 8 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS covering-designs <instance> IMPROVES <old> ->
<new>` / `MATCHES <value>` / `REACHES <value> (this file: <new>)`; exit 3 and
`VALID-BELOW covering-designs <instance> <value> (this file: <new>)`, not a pass; exit 1 and `FAIL ...`
(names a set of points in no block); exit 2 and `ERROR ...`. Tests:
`python -I -B problems/covering-designs/test_check.py`.

## Working rules

As `docs/problem-batch.md`: write only under `work/<instance>/`; never edit this file,
`instances.tsv`, `check.py`, `test_check.py` or `examples/`.
