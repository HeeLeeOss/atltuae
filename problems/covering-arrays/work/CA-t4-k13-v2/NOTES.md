# CA-t4-k13-v2: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t4-k13-v2.txt` has 32 rows, and the
checker, run as
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t4-k13-v2/results/CA-t4-k13-v2.txt`,
exits 0 and prints:

```
PASS covering-arrays CA-t4-k13-v2 MATCHES 32
```

This is a calibration instance: 32 was already the known optimum, and this only reproduces it.

Checkpoint: `state/symtabu.txt` (next job 288 of 2,432). The command that continues from it, from
the repository root:

```
python -I -B problems/covering-arrays/work/CA-t4-k13-v2/search/symtabu.py
```

It would only look for another 32-row array and replace the certificate with it. To repeat the
original run instead, delete `state/symtabu.txt` first (checked in a scratch folder with
Python 3.14.11 and `--workers 8`: the same certificate, byte for byte, in 53 s).

## What was tried

One program, `search/symtabu.py` (Python standard library). It asks that the array be unchanged by
a chosen symmetry: a permutation of the 13 columns that may also swap the symbols of some columns.
The rows then come in whole orbits, and a tabu search picks orbits with 32 rows in total: take out
one or two, refill with those covering the most missing 4-column tuples, repeat. The symmetry is
not assumed known: the program lists all those with a group of 6 to 32 elements (2,432) and tries
them in a fixed shuffled order. No published array was used.

In a symmetry's name, `4-` is a cycle of 4 columns that swaps symbols once on the way round, `4+`
one that does not, and `/c` adds "the complement of every row is a row".

| Run | Time | What it gave |
|---|---|---|
| Defaults (`--steps 3000 --low 6 --high 32 --seed 0`), 24 workers, one run per symmetry | 25.7 s | Jobs 0 to 287 done; one reached full coverage: job 286, symmetry `4-.4-.2-.1-.1-.1-` (group of 8), at step 222. This is the certificate |
| `--only 4-.4-.2-.1-.1-.1- --survey 48 --workers 6` | 4.8 s | 48 of 48 runs reached full coverage |
| No symmetry: `--only 1+.1+.1+.1+.1+.1+.1+.1+.1+.1+.1+.1+.1+ --survey 4 --workers 4 --steps 1500` | 26.5 s | 0 of 4; 167 to 189 of 11,440 tuples still missing |
| Complements only: the same name with `/c`, `--survey 4 --workers 4 --steps 3000` | 16.3 s | 0 of 4; 12 to 21 of 5,720 tuple orbits still missing |

The last three ran after the certificate was found, at the same time as each other and the repeat
run, so their times are rough; a survey writes no file.

In the first run the closest other symmetries were `13+/c` (3 tuple orbits missing), then
`4+.4+.2+.1-.1+.1+/c`, `5-.5-.2+.1-/c` and `6+.3-.2+.1-.1-/c` (4 each). Each had one short run, so
this is not evidence that 32 rows are impossible with them, or without symmetry. Nothing here says
how the method does on another cell.

## Checks

`python -I -B problems/covering-arrays/test_check.py`: passes (`Ran 16 tests`, `OK`).

Not run, as the task says: the JavaScript checks (CI runs them) and `problems/verify_all.py`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
