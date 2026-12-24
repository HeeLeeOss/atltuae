# CA-t3-k20-v2: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t3-k20-v2.txt` has 18 rows, and the
checker, run as
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t3-k20-v2/results/CA-t3-k20-v2.txt`,
exits 0 and prints:

```
PASS covering-arrays CA-t3-k20-v2 MATCHES 18
```

This is a calibration instance: 18 was already the known optimum, and this only reproduces it.

Checkpoint: `state/orbits.txt` (next seed 24). The command that continues from it, from the
repository root:

```
python -I -B problems/covering-arrays/work/CA-t3-k20-v2/search/orbits.py
```

It would only look for another 18-row array and replace the certificate with it. To repeat the
original run instead, delete `state/orbits.txt` first; seed 0 then gives the same certificate
(checked, byte for byte, in a scratch folder with Python 3.14.11 and 4 workers).

## What was tried

One program, `search/orbits.py` (Python standard library): a randomised backtracking search that
adds columns to an 18-row array, keeping only columns that still fit. Two choices make it small:

- Every column has nine 1s. That was an assumption, not something proved necessary. A column and
  its complement count as one candidate, which leaves 24,310 candidates.
- The array is forced to be unchanged by a chosen row permutation (with columns permuted, and
  complemented where needed), so columns are added in whole orbits.

The certificate uses a permutation with three row cycles of length 5 and three rows left over:
there are 3,255 usable orbits, and it consists of 4 orbits of 5 columns. No published array was used.

The search: `orbits.py` with its defaults (`--cycles 5,5,5 --steps 2000`), seeds 0 to 23,
24 workers, 0.2 s. All 24 runs reached 20 columns; seed 0, after 8 orbit additions, is the
certificate. Before it, a comparison of symmetries (`--survey 24 --steps 1000` with the options
shown; a survey writes no file), each taking under 0.5 s for its 24 runs:

| Options | Row symmetry | Most columns reached: columns x runs |
|---|---|---|
| `--cycles 5,5,5` | three 5-cycles | 20x24 |
| `--cycles 8,8` | two 8-cycles | 17x24 |
| `--cycles 17` | one 17-cycle | 17x24 |
| `--cycles 4,4,4,4` | four 4-cycles | 17x21 16x3 |
| `--cycles 6,6,6` | three 6-cycles | 15x20 13x4 |
| `--cycles 15,3` | a 15-cycle and a 3-cycle | 15x24 |
| `--cycles 10,5,2` | cycles of 10, 5 and 2 | 15x24 |
| `--cycles 7,7` | two 7-cycles | 15x24 |
| `--cycles 3,3,3,3,3,3` | six 3-cycles | 15x1 13x20 12x1 10x2 |
| `--cycles 10,5` | cycles of 10 and 5 | 10x24 |
| `--cycles 9,9` | two 9-cycles | 9x24 |
| `--cycles 18` | one 18-cycle | 9x24 |

With `--fold` (9 rows followed by their complements; the cycles act on the 9 rows), also under
0.5 s each:

| Options | Most columns reached: columns x runs |
|---|---|
| `--fold --cycles 1` | 8x19 7x5 |
| `--fold --cycles 2,2,2,2` | 9x6 8x18 |
| `--fold --cycles 3,3` | 10x9 9x15 |
| `--fold --cycles 3,3,3` | 9x13 7x11 |
| `--fold --cycles 4,4` | 10x12 9x12 |
| `--fold --cycles 5` | 8x24 |
| `--fold --cycles 6,3` | 9x24 |
| `--fold --cycles 7` | 9x11 8x13 |
| `--fold --cycles 8` | 9x22 8x2 |
| `--fold --cycles 9` | 9x24 |

After the certificate was found, two more surveys:

| Options | Time | Most columns reached: columns x runs |
|---|---|---|
| `--cycles 5,5,5 --steps 1000 --survey 1000` | 0.9 s | 20x991 15x9 |
| `--cycles 1 --steps 1000 --survey 24` (no symmetry) | 0.3 s | 13x4 12x10 11x10 |

So this symmetry makes the cell easy. The other options were tried only this briefly. The search
drops a branch once it cannot lead to 20 columns, and a run may stop at its step limit, so the
smaller numbers are neither the most columns possible under those symmetries nor evidence that 20
is impossible there. Nothing here says how the method does on another cell.

## Checks

`python -I -B problems/covering-arrays/test_check.py`: passes (`Ran 16 tests`, `OK`).

Not run, as the task says: the JavaScript checks (CI runs them) and `problems/verify_all.py`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
