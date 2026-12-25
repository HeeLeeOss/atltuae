# CA-t3-k6-v3: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t3-k6-v3.txt` has 33 rows, and
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t3-k6-v3/results/CA-t3-k6-v3.txt`
exits 0 and prints:

```
PASS covering-arrays CA-t3-k6-v3 MATCHES 33
```

This is a calibration instance: 33 was already the known optimum, and this only reproduces it.

Checkpoint: `state/anneal.txt` (next seed 2). The command that continues from it, from the
repository root:

```
python -I -B problems/covering-arrays/work/CA-t3-k6-v3/search/anneal.py
```

It would only look for another 33-row array and replace the certificate with it. To repeat the
original run instead, delete `state/anneal.txt` first; seed 1 then gives the same certificate.

## What was tried

One method, simulated annealing (`search/anneal.py`, Python standard library), with and without a
prescribed symmetry, run with Python 3.14.11 and 24 workers. It starts from a random array. The
cost is the number of (column triple, symbol triple) combinations no row shows. A move changes one
random cell; the temperature falls geometrically from 0.7 to 0.12. The program follows the
strength-2 one in `../CA-t2-k7-v5/search/`, with the cost rewritten for strength 3 and the symmetry
options added. No published array was looked up or copied, and the network was not used.

The symmetry options build the 33 rows from a smaller random starter array and permutations of the
symbols applied to every cell:

| `--symmetry` | The 33 rows |
|---|---|
| `none` (default) | 33 free rows |
| `swap` | 16 starter rows, their images under 1 <-> 2, and the row 000000 |
| `shift` | 11 starter rows and their images under adding 1 and 2 mod 3 |
| `all` | 5 starter rows, their images under all 6 permutations, and the 3 constant rows |

In the order they were run (a survey writes no file):

| Run | Time | What it gave |
|---|---|---|
| Survey, `none`, 1,000,000 moves, seeds 0 to 47 | 4.0 s | 24 of 48 runs ended at cost 0 |
| Survey, `swap`, 1,000,000 moves, seeds 0 to 47 | 0.8 s | 48 of 48 |
| Survey, `shift`, 1,000,000 moves, seeds 0 to 47 | 0.6 s | 48 of 48 |
| Survey, `all`, 100,000 moves, seeds 0 to 47 | 0.4 s | 48 of 48 |
| **The search**: the defaults, `none`, 3,000,000 moves, seeds from 0 | 7.7 s | Seed 0 ended at cost 18; seed 1 reached cost 0 after 243,547 moves: the certificate |
| The same from an empty checkpoint, in a scratch folder, 24 workers | 9.4 s | The identical certificate |
| The same again with 1 worker | 4.8 s | The identical certificate |
| Six surveys of seeds 0 to 239 | 38 s in all | The table below |

| Options | Time | Runs ending at cost 0 | Median moves to reach 0 | Commonest other final costs |
|---|---|---|---|---|
| `--steps 100000` | 3.3 s | 42 of 240 | 18,451 | 10 (88 runs), 20 (25) |
| `--steps 300000` | 8.5 s | 68 of 240 | 30,223 | 10 (91), 20 (61) |
| `--steps 1000000` | 21.6 s | 104 of 240 | 67,280 | 20 (62), 10 (43) |
| `--symmetry swap --steps 100000` | 2.2 s | 151 of 240 | 11,854 | 9 (65), 5 (13) |
| `--symmetry shift --steps 100000` | 1.8 s | 155 of 240 | 2,903 | 8 (83), 6 (2) |
| `--symmetry all --steps 100000` | 0.5 s | 240 of 240 | 2,773 | none |

All with `--survey 240`. The median counts only the runs that reached 0. With a symmetry the cost
counts classes of symbol triples, not single ones, so final costs are not comparable between
symmetries.

What this shows: plain annealing is enough for this cell, and each symmetry tried raised the share
of short runs that succeed. The certificate comes from the plain search, which assumes no symmetry.
Temperatures were not tuned. Larger strength-3 cells were not tried here, so nothing is shown about
them.

## Checks

`python -I -B problems/covering-arrays/test_check.py` passes: `Ran 16 tests in 5.562s`, `OK`.

Not run, as the task says: the JavaScript checks (CI runs them) and `problems/verify_all.py`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
