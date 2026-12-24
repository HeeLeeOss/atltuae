# CA-t2-k20-v3: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t2-k20-v3.txt` has 15 rows, and the
checker, run as
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t2-k20-v3/results/CA-t2-k20-v3.txt`,
exits 0 and prints:

```
PASS covering-arrays CA-t2-k20-v3 MATCHES 15
```

This is a calibration instance: 15 was already the known optimum, and this only reproduces it.

Checkpoint: `state/anneal.txt` (next seed 20). The command that continues from it, from the
repository root:

```
python -I -B problems/covering-arrays/work/CA-t2-k20-v3/search/anneal.py
```

It would only look for another 15-row array and replace the certificate with it. To repeat the
original run instead, delete `state/anneal.txt` first; seed 11 then gives the same certificate
(checked, byte for byte, in a scratch folder with Python 3.14.11 and 4 workers).

## What was tried

One program, `search/anneal.py` (Python standard library): simulated annealing from random starts,
on arrays forced to have a cyclic symmetry of a chosen order. The certificate has order 5: the
rows form 3 cycles of 5 and the columns 4 orbits of 5, so the array is a 3 x 4 grid of 5 x 5
circulant blocks and only 60 of its 300 cells are free. No published array was used.

The cost counts symbol pairs not shown, over one representative of each class of column pairs.
It is 0 exactly for a covering array, but costs under different symmetries are not on one scale.
The temperature falls geometrically from 0.7 to 0.12 in every run.

First, a short comparison of symmetries: 100,000 moves per run, seeds 0 to 47, 24 workers
(`--survey 48 --steps 100000` with the options shown; a survey writes no file).

| Symmetry | Options | Time | Lowest costs reached | Runs reaching 0 |
|---|---|---|---|---|
| Order 5 | `--order 5` | 5 s | 0 to 6 | 3 of 48 |
| Order 3 | `--order 3` | 4 s | 12 to 19 | 0 of 48 |
| Order 3, adding 1 to every symbol | `--order 3 --twist 1` | 4 s | 5 to 11 | 0 of 48 |
| Order 2 | `--order 2` | 3 s | 14 to 23 | 0 of 48 |
| Order 4 | `--order 4` | 6 s | 5 to 9 | 0 of 48 |
| None (plain annealing) | `--order 1` | 3 s | 25 to 39 | 0 of 48 |

Order 5 was then used, with 300,000 moves per run:

| Run | Time | What it gave |
|---|---|---|
| The search: seeds 0 to 19, 20 workers | 8 s | 2 of 20 runs reached 0; seed 11, after 42,823 moves, is the certificate |
| The same from an empty checkpoint, scratch folder, 4 workers | 26 s | The identical certificate |
| `--survey 120 --workers 12` | 67 s | 16 of 120 runs reached 0 (8 ended at 1, 40 at 3, 45 at 4, 11 at 5); median 56,610 moves to reach 0 |
| Plain annealing for comparison: `--order 1 --steps 1000000 --survey 16 --workers 8` | 22 s | 0 of 16 runs reached 0; lowest costs 21 to 30 |

The last three ran at the same time, so their times are somewhat longer than each alone.

So order-5 symmetry makes this cell easy: about 1 run in 8 succeeds. The other symmetries and
plain annealing were tried only briefly, with untuned temperatures, so their failures do not show
that they cannot work. Nothing here says how the method does on another cell.

## Checks

`python -I -B problems/covering-arrays/test_check.py`: passes (`Ran 16 tests`, `OK`).

Not run, as the task says: the JavaScript checks (CI runs them) and `problems/verify_all.py`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
