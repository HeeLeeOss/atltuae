# Small and shallow sorting networks

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** combinatorial optimisation, decided by an exhaustive check (the 0-1 principle).
**Instances:** 29 tasks, from `instances.tsv`: 12 calibration (proved or reported optimal), 17 open.
One more row, `size-8`, is the shipped example and has no task.

## Statement

In our words: a comparator network on n channels is a sequence of comparators, each putting the
smaller of two channels' values on the lower channel and the larger on the higher. It is a sorting
network if it sorts every input. Its size is its number of comparators; its depth is its number of
layers when each comparator runs as soon as it can. S(n) and D(n) are the least size and the least
depth of a sorting network on n channels.

> "The size of a comparator network is the number of comparators it contains. The depth of a
> comparator network is the maximum number of comparators along any path from input to output. A
> sorting network is a comparator network that sorts its inputs into non-decreasing order."

| Field | Value |
|---|---|
| Quotation from | "Depth-13 Sorting Networks for 28 Channels", arXiv 2511.04107 v2 (22 Nov 2025), <https://arxiv.org/abs/2511.04107> |
| Licence | CC BY 4.0 (not on the MIT input list for `ai-full` projects; a one-paragraph quotation with citation, owner to confirm). MIT alternative: Leaps in Bounds, "Smallest sorting networks": "$S(n)$ is the smallest number of comparators in a sorting network on $n$ inputs." |
| Values from | The list of best known sorting networks, <https://bertdobbelaere.github.io/sorting_networks.html>, last changed 2026-12-24. The page states no licence; the same file is in the MIT-licensed SorterHunter repository. Values are cited, not copied |
| Retrieved | 2026-12-24 |

## What the checker decides

The network sorts all 2^n inputs of zeros and ones (so every input), and its stated size and depth
are exactly its own. A pass proves S(n) <= size and D(n) <= depth. The file's name says which
measure is being worked (`size-<n>` or `depth-<n>`), and the PASS line compares that measure with
`instances.tsv`: `IMPROVES` (open instances only), `MATCHES` or `REACHES`; a valid file short of it is `VALID-BELOW`, which is not a pass.

## Instances and their status (read 2026-12-24)

| Channels | Best size | Size status | Best depth | Depth status |
|---|---|---|---|---|
| 8 to 12 | 19, 25, 29, 35, 39 | proved optimal | 6, 7, 7, 8, 8 | proved optimal |
| 13 | 45 | **reported** optimal (2026 preprint, not verified, not yet adopted by the list) | 9 | proved optimal |
| 14, 15 | 51, 56 | open (lower bounds 50 and 55 if the preprint holds) | 9, 9 | proved optimal |
| 16 | 60 | **reported** optimal (same preprint) | 9 | proved optimal |
| 17 | 71 | open | 10 | proved optimal |
| 18 to 20 | 77, 85, 91 | open | 11, 11, 11 | open (lower bound 10) |
| 21 to 24 | 99, 106, 114, 120 | open | 12 each | open (lower bound 10) |

Calibration tasks: size 9 to 13 and 16; depth 8, 9, 11, 13, 16, 17. Open tasks: size 14, 15,
17 to 24; depth 18 to 24. The preprint is "Sorting networks on 13 to 20 inputs need 45, 50, 55,
60, 66, 71, 76 and 81 comparators", <https://doi.org/10.5281/zenodo.24803196> (CC BY 4.0).

## Result file

File name: `size-<n>.txt` or `depth-<n>.txt`, in `work/<that name>/results/`.

```
problem: sorting-networks
channels: 8
size: 19
depth: 6

0,1 2,3 0,2 1,3 1,2 4,5 6,7 4,6 5,7 5,6
0,4 2,6 2,4 1,5 3,7 3,5 1,2 3,4 5,6
```

Comparators are `i,j` (0-based, i < j), separated by spaces or line breaks, applied in order.
Printable ASCII only. **Limits:** 2 to 24 channels; at most 1,000 comparators (about one second
at 24 channels); file up to 8 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS sorting-networks <instance> IMPROVES <old> ->
<new>` / `MATCHES <value>` / `REACHES <value> (this file: <new>)`; exit 3 and
`VALID-BELOW sorting-networks <instance> <value> (this file: <new>)`, not a pass; exit 1 and `FAIL ...`
(names an unsorted 0-1 input); exit 2 and `ERROR ...`. Tests:
`python -I -B problems/sorting-networks/test_check.py`.

## Working rules

As `docs/problem-batch.md`: write only under `work/<instance>/`; never edit this file,
`instances.tsv`, `check.py`, `test_check.py` or `examples/`.
