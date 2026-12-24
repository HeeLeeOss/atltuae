# CA-t2-k7-v4: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t2-k7-v4.txt` has 21 rows, and
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t2-k7-v4/results/CA-t2-k7-v4.txt`
exits 0 and prints:

```
PASS covering-arrays CA-t2-k7-v4 MATCHES 21
```

This is a calibration instance: 21 was already the known optimum, and this only reproduces it.

Checkpoint: `state/anneal.txt` (next seed 24). The command that continues from it, from the
repository root:

```
python -I -B problems/covering-arrays/work/CA-t2-k7-v4/search/anneal.py
```

It would only look for another 21-row array and replace the certificate with it.

## What was tried

One approach, simulated annealing (`search/anneal.py`, Python standard library), run with
Python 3.14.11. The program is the one in `../CA-t2-k6-v4/search/`, with only the array size and
names changed. It starts from a random 21 x 7 array. The cost is the number of (column pair, symbol
pair) combinations no row shows. A move changes one random cell; the temperature falls
geometrically from 0.7 to 0.12. No published array or construction was used.

| Run | Time | What it gave |
|---|---|---|
| The search: 3,000,000 moves per run, seeds from 0, 24 workers | 3 s | Cost 0 at seed 4 after 1,786,395 moves: the certificate |
| The same from an empty checkpoint, in a scratch folder | 3 s | The identical certificate |

Seed 4 was the first of 24 parallel runs to finish at cost 0, not the only one that succeeds. A
repeat can therefore stop at another seed and give a different 21-row array, depending on timing.

After the search, the method was measured on seeds 0 to 239 at three run lengths, with
`--survey 240 --steps <moves>` (writes no file) and 24 workers. The temperatures are those of
CA-t2-k6-v4 and were not tuned here.

| Moves per run | Time | Runs ending at cost 0 | cost 1 | cost 2 | cost 3 |
|---|---|---|---|---|---|
| 300,000 | 5 s | 21 of 240 | 140 | 74 | 5 |
| 1,000,000 | 13 s | 64 of 240 | 169 | 7 | 0 |
| 3,000,000 | 36 s | 133 of 240 | 107 | 0 | 0 |

So the method works on this cell, and longer runs succeed more often. At each of these lengths it
succeeds less often than its notes report for CA-t2-k6-v4 (209, 237 and 240 of 240). This says
nothing about larger cells, which were not tried here.

## Checker tests

`python -I -B problems/covering-arrays/test_check.py` passes: `Ran 16 tests in 6.314s`, `OK`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
