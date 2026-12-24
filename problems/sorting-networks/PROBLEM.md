# Small and shallow sorting networks

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** combinatorial optimisation, decided by an exhaustive check (the 0-1 principle).
**Expected length:** days, without end (17 to 24 channels, two measures each).

## Statement (verbatim)

> QUOTE PENDING. The owner pastes the exact sentences that define a sorting network, its size and
> its depth, and that state which sizes and depths are known optimal, from the source below, at
> admission. Nobody else writes this section, and the working agent never edits it.

| Field | Value |
|---|---|
| Source | <https://bertdobbelaere.github.io/sorting_networks.html> (the list of best known networks); definitions also at <https://en.wikipedia.org/wiki/Sorting_network> |
| Licence | The list page: **licence to confirm** (none recorded in the owner's notes). Wikipedia: CC BY-SA 4.0, not on the MIT import list, so **to confirm** as for the other problems. |
| Retrieved | pending |

## What the checker decides (our wording, MIT)

A network on `channels` channels is a sequence of comparators (i, j), i < j, each putting the
smaller value on channel i and the larger on channel j. Its size is the number of comparators;
its depth is the number of layers when each comparator runs as soon as the comparators before
it on its two channels have run. `check.py` passes only if the network sorts all
2^channels inputs of zeros and ones (so, by the 0-1 principle, every input) and the stated size
and depth are exactly the network's. A pass proves: the least size of a sorting network on that
many channels is at most `size`, and the least depth is at most `depth`.

## Instances and what counts as progress

Two files per channel count n, from 9 to 24: `work/results/size-<n>.txt` (the smallest size
found, depth free) and `work/results/depth-<n>.txt` (the smallest depth found, size free).
Progress is a passing file with a smaller size or depth than the one on the default branch.
A network that matches a published best value, built independently, is worth keeping.
Above 24 channels this checker refuses the file (2^n-bit integers grow too large); that limit is
the checker's, not the problem's.

## Reference values (all to confirm)

Optimal sizes for 1 to 12 channels, recalled and **not confirmed**: 0, 1, 3, 5, 9, 12, 16, 19,
25, 29, 35, 39. The best known sizes and depths for 13 to 24 channels are on the list page; the
owner copies them here at admission. The working agent is not told any value is open.

## Result file

```
problem: sorting-networks
channels: 8
size: 19
depth: 6

0,1 2,3 0,2 1,3 1,2 4,5 6,7 4,6 5,7 5,6
0,4 2,6 2,4 1,5 3,7 3,5 1,2 3,4 5,6
```

Comparators are `i,j` tokens (0-based channels, i < j) separated by spaces or line breaks, applied
in the order written. ASCII only; up to 8 MiB.

## Checker

`python -I -B check.py <result-file>`: exit 0 and `PASS sorting-networks channels=<n> size=<s>
depth=<d>`; exit 1 and `FAIL sorting-networks <reason>` (a counterexample input is named);
exit 2 and `ERROR sorting-networks <reason>`. Tests: `python -I -B -m unittest discover -s
problems/sorting-networks` (known good, known bad, 13 tampered variants, and agreement with
direct simulation of every 0-1 input on 80 random networks).

## Working rules

As `docs/problem-batch.md`: write only under `work/`; never edit this file, `check.py`,
`test_check.py` or `examples/`.
