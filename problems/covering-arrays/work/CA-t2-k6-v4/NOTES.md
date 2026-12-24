# CA-t2-k6-v4: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t2-k6-v4.txt` has 19 rows, and
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t2-k6-v4/results/CA-t2-k6-v4.txt`
exits 0 and prints:

```
PASS covering-arrays CA-t2-k6-v4 MATCHES 19
```

This is a calibration instance: 19 was already the known optimum, and this only reproduces it.

Checkpoint: `state/anneal.txt` (next seed 24). The command that continues from it, from the
repository root:

```
python -I -B problems/covering-arrays/work/CA-t2-k6-v4/search/anneal.py
```

It would only look for another 19-row array and replace the certificate with it.

## What was tried

One approach, simulated annealing (`search/anneal.py`, Python standard library), run with
Python 3.14.11. The program is the one in `../CA-t2-k10-v3/search/`, with only the array size and
names changed. It starts from a random 19 x 6 array. The cost is the number of (column pair, symbol
pair) combinations no row shows. A move changes one random cell; the temperature falls
geometrically from 0.7 to 0.12. No published array or construction was used.

| Run | Time | What it gave |
|---|---|---|
| The search: 3,000,000 moves per run, seeds from 0, 24 workers | 2 s | Cost 0 at seed 19 after 939,041 moves: the certificate |
| The same from an empty checkpoint, in a scratch folder | 2 s | The identical certificate |

Seed 19 was the first of 24 parallel runs to finish, not the only one that succeeds. A repeat can
therefore stop at another seed and give a different 19-row array, depending on timing.

The method was also measured on seeds 0 to 239 at three run lengths, with
`--survey 240 --steps <moves>` (writes no file). The temperatures are those of CA-t2-k10-v3 and
were not tuned here. The first and third surveys ran before the search.

| Moves per run | Workers | Time | Runs ending at cost 0 | cost 1 | cost 2 | cost 3 |
|---|---|---|---|---|---|---|
| 300,000 | 24 | 3 s | 209 of 240 | 20 | 1 | 10 |
| 1,000,000 | 20 | 7 s | 237 of 240 | 3 | 0 | 0 |
| 3,000,000 | 24 | 16 s | 240 of 240 | 0 | 0 | 0 |

So the method works on this cell, which is an easy one for it. This says nothing about larger
cells, which were not tried here.

## Checker tests

`python -I -B problems/covering-arrays/test_check.py` passes: `Ran 16 tests in 8.943s`, `OK`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
