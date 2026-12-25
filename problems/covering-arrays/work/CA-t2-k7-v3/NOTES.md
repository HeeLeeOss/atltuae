# CA-t2-k7-v3: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t2-k7-v3.txt` has 12 rows, and
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t2-k7-v3/results/CA-t2-k7-v3.txt`
exits 0 and prints:

```
PASS covering-arrays CA-t2-k7-v3 MATCHES 12
```

This is a calibration instance: 12 was already the known optimum, and this only reproduces it.

Checkpoint: `state/anneal.txt` (next seed 24). The command that continues from it, from the
repository root:

```
python -I -B problems/covering-arrays/work/CA-t2-k7-v3/search/anneal.py
```

It would only look for another 12-row array and replace the certificate with it.

## What was tried

One approach, simulated annealing (`search/anneal.py`, Python standard library), run with
Python 3.14.11. The program is the one in `../CA-t2-k6-v4/search/`, with only the array size and
names changed. It starts from a random 12 x 7 array. The cost is the number of (column pair, symbol
pair) combinations no row shows. A move changes one random cell; the temperature falls
geometrically from 0.7 to 0.12. No published array or construction was used.

| Run | Time | What it gave |
|---|---|---|
| The search: up to 3,000,000 moves per run, seeds from 0, 24 workers | 1 s | Cost 0 at seed 2 after 575,967 moves: the certificate |
| The same from an empty checkpoint, in a scratch folder | 1 s | The identical certificate |

Seed 2 was the first of 24 parallel runs to finish, not necessarily the only one that would
succeed. A repeat can therefore stop at another seed and give a different 12-row array, depending
on timing.

Before the search, the method was measured on seeds 0 to 239 at three run lengths with 24 workers,
with `--survey 240 --steps <moves>` (writes no file). The temperatures are those of the earlier
program and were not tuned here.

| Moves per run | Time | Runs ending at cost 0 | cost 1 | cost 2 | cost 3 | Median moves to reach 0 |
|---|---|---|---|---|---|---|
| 100,000 | 1 s | 126 of 240 | 0 | 112 | 2 | 50,489 |
| 300,000 | 2 s | 213 of 240 | 0 | 27 | 0 | 125,865 |
| 1,000,000 | 6 s | 240 of 240 | 0 | 0 | 0 | 351,631 |

So the method works on this cell, which is an easy one for it. This says nothing about larger
cells, which were not tried here.

## Checker tests

`python -I -B problems/covering-arrays/test_check.py` passes: `Ran 16 tests in 7.022s`, `OK`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
