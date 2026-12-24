# CA-t2-k10-v3: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t2-k10-v3.txt` has 14 rows, and the
checker prints:

```
PASS covering-arrays CA-t2-k10-v3 MATCHES 14
```

This is a calibration instance: 14 was already the known optimum, and this only reproduces it.

Checkpoint: `state/anneal.txt` (next seed 24). The command that continues from it, from the
repository root:

```
python -I -B problems/covering-arrays/work/CA-t2-k10-v3/search/anneal.py
```

It would only look for another 14-row array and replace the certificate with it. To repeat the
original run instead, delete `state/anneal.txt` first; seed 2 then gives the same certificate
(checked, byte for byte, with Python 3.14.11 on 24 workers).

## What was tried

One approach, simulated annealing (`search/anneal.py`, Python standard library). It starts from a
random 14 x 10 array. The cost is the number of (column pair, symbol pair) combinations no row
shows. A move changes one random cell; the temperature falls geometrically from 0.7 to 0.12. No
published array or construction was used.

| Run | Time | What it gave |
|---|---|---|
| The search: 3,000,000 moves per run, seeds from 0, 24 workers | 3 s | Cost 0 at seed 2 after 1,629,469 moves: the certificate |
| The same from an empty checkpoint, in a scratch folder | 3 s | The identical certificate |

Then the method was measured on seeds 0 to 239 at three run lengths, 24 workers, with
`--survey 240 --steps <moves>` (writes no file). These settings were the first ones tried and were
not tuned.

| Moves per run | Time | Runs ending at cost 0 | cost 1 | cost 2 | cost 3 |
|---|---|---|---|---|---|
| 300,000 | 4 s | 7 of 240 | 72 | 152 | 9 |
| 1,000,000 | 16 s | 20 of 240 | 172 | 48 | 0 |
| 3,000,000 | 44 s | 74 of 240 | 165 | 1 | 0 |

So the method works on this cell: about 3 in 10 runs of 3,000,000 moves succeed. This says nothing
about how it does on larger cells, which were not tried.
