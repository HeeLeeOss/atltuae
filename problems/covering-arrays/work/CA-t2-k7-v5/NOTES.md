# CA-t2-k7-v5: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t2-k7-v5.txt` has 29 rows, and
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t2-k7-v5/results/CA-t2-k7-v5.txt`
exits 0 and prints:

```
PASS covering-arrays CA-t2-k7-v5 MATCHES 29
```

This is a calibration instance: 29 was already the known optimum, and this only reproduces it.

Checkpoint: `state/anneal.txt` (next seed 24). The command that continues from it, from the
repository root:

```
python -I -B problems/covering-arrays/work/CA-t2-k7-v5/search/anneal.py
```

It would only look for another 29-row array and replace the certificate with it.

## What was tried

One approach, simulated annealing (`search/anneal.py`, Python standard library), run with
Python 3.14.11 and 24 workers. The program is the one in `../CA-t2-k6-v4/search/`, with only the
array size and names changed. It starts from a random 29 x 7 array. The cost is the number of
(column pair, symbol pair) combinations no row shows. A move changes one random cell; the
temperature falls geometrically from 0.7 to 0.12. No published array or construction was used.

In the order they were run:

| Run | Time | What it gave |
|---|---|---|
| Survey of seeds 0 to 47, 3,000,000 moves per run (writes no file) | 6 s | 16 of 48 runs ended at cost 0 |
| The search: 3,000,000 moves per run, seeds from 0 | 2 s | Cost 0 at seed 19 after 955,902 moves: the certificate |
| The same from an empty checkpoint, in a scratch folder | 2 s | Cost 0 at seed 10 after 972,940 moves: a different 29-row array, which also passes the checker |
| Four surveys of seeds 0 to 239 (writes no file) | 142 s in all | The table below |

The search stops at the first of its 24 parallel runs to finish at cost 0, so a repeat can stop
at another seed, depending on timing, as the second search did.

The surveys use `--survey 240 --steps <moves>`:

| Moves per run | Time | Runs ending at cost 0 | cost 4 | cost 5 | cost 6 | cost 7 | cost 8 | cost 9 or more |
|---|---|---|---|---|---|---|---|---|
| 300,000 | 3 s | 65 of 240 | 8 | 0 | 17 | 3 | 67 | 80 |
| 1,000,000 | 9 s | 58 of 240 | 4 | 0 | 57 | 10 | 107 | 4 |
| 3,000,000 | 29 s | 71 of 240 | 3 | 0 | 106 | 22 | 38 | 0 |
| 10,000,000 | 101 s | 100 of 240 | 14 | 0 | 124 | 1 | 1 | 0 |

No run ended at cost 1, 2 or 3. Failed runs gather at cost 6 and 8, and most still fail at
10,000,000 moves, so on this cell many short runs from different seeds reach cost 0 sooner than
fewer long ones. The temperatures were not tuned here. This says nothing about larger cells,
which were not tried here.

## Checker tests

`python -I -B problems/covering-arrays/test_check.py` passes: `Ran 16 tests in 5.324s`, `OK`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
