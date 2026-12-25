# CA-t2-k6-v6: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t2-k6-v6.txt` has 41 rows, and
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t2-k6-v6/results/CA-t2-k6-v6.txt`
exits 0 and prints:

```
PASS covering-arrays CA-t2-k6-v6 MATCHES 41
```

This is a calibration instance: 41 was already the known optimum, and this only reproduces it.

Checkpoint: `state/anneal.txt` (next seed 24). The command that continues from it, from the
repository root:

```
python -I -B problems/covering-arrays/work/CA-t2-k6-v6/search/anneal.py
```

It would only look for another 41-row array and replace the certificate with it. To repeat the
original run instead, delete `state/anneal.txt` first; seed 0 then gives the same certificate
(checked, byte for byte, in a scratch folder with Python 3.14.11 and 4 workers).

## What was tried

One program, `search/anneal.py` (Python standard library): simulated annealing from random starts,
on arrays forced to have a chosen symmetry. No published array was used.

The certificate's symmetry has order 5: adding 1 (mod 5) to the symbols 0 to 4, and keeping 5,
turns the array into itself. Since 41 = 8 x 5 + 1, the rows are 8 cycles of 5 and the unchanged row
`5 5 5 5 5 5`, so only 8 x 6 = 48 cells are free. For each column pair, the 35 symbol pairs other
than (5, 5) fall into 7 classes, which the 8 free rows must all show.

The cost is the number of classes of (column pair, symbol pair) not shown. It is 0 exactly for a
covering array, but costs under different symmetries are not on one scale. The temperature falls
geometrically from 0.7 to 0.12 in every run; it was not tuned.

First, a short comparison of symmetries: 300,000 moves per run, seeds 0 to 47, 24 workers
(`--survey 48` with the options shown; a survey writes no file).

| Symmetry | Options | Time | Lowest costs reached | Runs reaching 0 |
|---|---|---|---|---|
| Order 5 on symbols | `--symbols 123405` (the default) | 1 s | 0 | 48 of 48 |
| Order 5 on symbols and columns | `--symbols 123405 --columns 123405` | 2 s | 1 to 3 | 0 of 48 |
| Order 3 on symbols (two 3-cycles) and columns | `--symbols 120453 --columns 120453` | 3 s | 1 to 3 | 0 of 48 |
| Order 3 on symbols (one 3-cycle) | `--symbols 120345` | 3 s | 51 to 54 | 0 of 48 |
| Order 2 on symbols (one swap) | `--symbols 102345` | 3 s | 75 to 82 | 0 of 48 |
| None (plain annealing) | `--symbols 012345` | 2 s | 2 to 12 | 0 of 48 |

Two more were asked for and cannot be used: `--symbols 123450` (order 6) and `--symbols 103254`
(order 2) leave no row unchanged, and 41 rows would need 5 and 1 such rows.

Order 5 on symbols was then used, again with 300,000 moves per run:

| Run | Time | What it gave |
|---|---|---|
| The search: seeds 0 to 23, 24 workers | 1 s | 24 of 24 runs reached 0; seed 0, after 162,740 moves, is the certificate |
| The same from an empty checkpoint, scratch folder, 4 workers | 1 s | The identical certificate |
| `--survey 480 --workers 6` | 29 s | 480 of 480 runs reached 0; median 132,019 moves, most 240,399 |
| Plain annealing for comparison: `--symbols 012345 --steps 3000000 --survey 48 --workers 12` | 30 s | 0 of 48 runs reached 0; lowest costs 2 to 8 |

The last three ran at the same time as each other and the checker tests, so their times may be
longer than each alone.

So this symmetry makes the cell easy. The other symmetries and plain annealing were tried only
briefly, with untuned temperatures, so their failures do not show that they cannot work. Nothing
here says how the method does on another cell.

## Checks

`python -I -B problems/covering-arrays/test_check.py`: passes (`Ran 16 tests in 5.545s`, `OK`).

Not run, as the task says: the JavaScript checks (CI runs them) and `problems/verify_all.py`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
