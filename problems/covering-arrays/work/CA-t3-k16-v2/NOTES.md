# CA-t3-k16-v2: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t3-k16-v2.txt` has 17 rows, and the
checker, run as
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t3-k16-v2/results/CA-t3-k16-v2.txt`,
exits 0 and prints:

```
PASS covering-arrays CA-t3-k16-v2 MATCHES 17
```

This is a calibration instance: 17 was already the known optimum, and this only reproduces it.

Checkpoint: `state/orbits.txt` (next branch 4). The command that continues from it, from the
repository root:

```
python -I -B problems/covering-arrays/work/CA-t3-k16-v2/search/orbits.py
```

It would only look for another 17-row array and replace the certificate with it. To repeat the
original run instead, delete `state/orbits.txt` first; branch 3 then gives the same certificate
(checked, byte for byte, in a scratch folder with Python 3.14.11; continuing was checked there too).

## What was tried

One program, `search/orbits.py` (Python standard library): an exhaustive depth-first search for
arrays with a chosen symmetry. The symmetry permutes the 17 rows in cycles of given lengths, and
the 16 columns must be mapped among themselves, where a column and its 0/1 complement count as the
same. So the columns are a union of orbits, and the program looks for orbits that fit together. No
published array was used or looked up.

**The search that gave the certificate:** row cycles 8, 8, 1 (844 usable orbits), shuffle seed 0,
24 workers, 0.2 s. Branch 3 gave the array: 2 orbits of 8 columns.

Other row cycles were then tried, seed 0, 24 workers, with `--survey --minutes 1` (writes no file):

| Row cycles (`--cycles`) | Time | What it gave |
|---|---|---|
| 16,1 | 0.1 s | Array found, branch 0 |
| 8,8,1 | 0.2 s | Array found, branch 3 |
| 6,6,3,1,1 | 0.2 s | Array found, branch 3 |
| 5,5,5,1,1 | 0.2 s | Array found, branch 7 |
| 4,4,4,4,1 | 0.2 s | Array found, branch 0 |
| 3,3,3,3,3,1,1 | 0.3 s | Array found, branch 1 |
| 15,1,1 | 0.1 s | No usable orbit, so no array |
| 15,2 | 0.1 s | No usable orbit, so no array |
| 7,7,3 | 0.1 s | All branches done, no array |
| 5,5,5,2 | 0.9 s | All branches done, no array |
| 7,7,1,1,1 | 1.0 s | All branches done, no array |
| 3,3,3,3,3,2 | 40 s | All branches done, no array |
| 2,2,2,2,2,2,2,2,1 (6 workers, `--minutes 0.8`) | 48 s | Time ran out inside the first branches: says nothing |
| 1 repeated 17 times, which is no symmetry (6 workers, `--minutes 0.8`) | 48 s | Time ran out inside the first branches: says nothing |

Row cycles 8, 8, 1 with shuffle seeds 0 to 9 (4 workers): found in all 10, in 0.1 to 0.2 s each, in
branches 0 to 19.

So symmetry of order 3 or more makes this cell easy when the cycle lengths suit it. The "no array"
lines are this program's output, not independently checked. They also rest on a known theorem,
recalled and not looked up here: a strength-2 array on 2 symbols with 6 rows has at most 10 columns.
The program uses it to skip columns with fewer than 7 zeros or 7 ones. The certificate does not
depend on it. Nothing here says how the method does on another cell.

## Checks

`python -I -B problems/covering-arrays/test_check.py`: passes (`Ran 16 tests`, `OK`).

Not run, as the task says: the JavaScript checks (CI runs them) and `problems/verify_all.py`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
