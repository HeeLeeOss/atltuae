# CA-t2-k9-v4: notes

## Resume point

**The goal is not met: no covering array with 21 rows was found, so this task is not done.** The
certificate kept has 22 rows, which only equals the published value.
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t2-k9-v4/results/CA-t2-k9-v4.txt`
exits 0 and prints:

```
PASS covering-arrays CA-t2-k9-v4 MATCHES 22
```

The first acceptance criterion needs a line with `IMPROVES 22 -> `, which this is not.

To continue the 21-row search that came closest (checkpoint
`state/anneal-21x9-3i_3i_1i_1t_1t-3x6_1x3-1000000-0.7-0.12.txt`, next seed 48), from the repository root:

```
python -I -B problems/covering-arrays/work/CA-t2-k9-v4/search/anneal.py --rows 21 --columns 3i,3i,1i,1t,1t --cycles 3x6,1x3 --steps 1000000 --minutes 45
```

To continue the exact extension search (checkpoint `state/extend-21x5-100000.txt`, next seed 2080):

```
python -I -B problems/covering-arrays/work/CA-t2-k9-v4/search/extend.py --base 5 --steps 100000 --minutes 45
```

Either writes the certificate itself if it reaches 9 columns with 21 rows. More of the same looks
unpromising (see "What this suggests"); a different method may be a better use of a launch.

## What was tried

All in one launch of about 20 minutes on 2026-12-25, less than the hour allowed, with Python 3.14.11 on
24 cores, standard library only. Several searches ran at the same time, so times are longer than each
alone. No published array was used. The cost is the number of (column pair, symbol pair) combinations
that no row shows; 0 is a covering array. Unless stated, the temperature falls from 0.7 to 0.12; it was
not tuned.

`search/anneal.py` can force a symmetry: a permutation of rows, columns and symbols that maps the array
to itself. Its header explains the codes. Any symmetry of order above 1 has a power of prime order; only
orders 2 and 3 were searched.

### 22 rows, to check the method

| Run | Time | What it gave |
|---|---|---|
| Plain annealing, 3,000,000 moves, 72 seeds | 26 s | None at 0; costs 8 to 11 |
| Every order-2 type, 40,000 moves, 6 seeds each (414 types) | 71 s | None at 0; one type reached 4, the next best 10 |
| Every order-3 type, 60,000 moves, 12 seeds each (147 types) | 139 s | None at 0; lowest 6 |
| The type that reached 4 (two symbols swapped in every column; 9 row pairs and 4 fixed rows), 400,000 moves, 72 seeds | 22 s | 34 of 72 at 0 |
| The same, 96 seeds, with checkpoint | 11 s | 50 of 96 at 0; the first to finish, seed 3 after 16,293 moves, is the certificate |
| Order 3, `3i,3i,1i,1t,1t` with `3x6,1x4`, 300,000 moves, 48 seeds | 28 s | None at 0; lowest 6 |

### 21 rows, 9 columns (the goal)

| Run | Time | Lowest cost |
|---|---|---|
| Plain, 3,000,000 moves, 72 seeds | 26 s | 15 (most runs 17 to 19) |
| Plain, 10,000,000 moves, 28 seeds | 80 s | 17 |
| Every order-3 type, 100,000 moves, 24 seeds each (147 types) | not timed | 16 |
| Every order-3 type, 30,000 moves, 6 seeds each; then the best 20 types, 300,000 moves, 6 new seeds | 106 s | 16 in the second stage |
| Every order-2 type, 40,000 moves, 6 seeds each (290 types; the other 950 are impossible) | 77 s | 16 |
| Every order-2 type, 20,000 moves, 6 seeds each; then the best 24 types, 200,000 moves, 6 new seeds | 37 s | 16 in the second stage |
| Order 2, `2i,2i,2i,1s,1s,1s` with `2x9,1x3`, 1,000,000 moves, 16 seeds | 46 s | 17 |
| Order 3, `3i,3i,1i,1t,1t` with `3x6,1x3`, 1,000,000 moves, 48 seeds | 98 s | **14** (4 of 48 runs), the lowest of all |
| `search/repair.py`: symmetric 22-row arrays, best row removed, 2,000,000 plain moves from temperature 0.3; 96 seeds, 50 of which gave a 22-row array | 73 s | 16 (cost 18 before annealing in all 50) |

### 21 rows, fewer columns

A 21 x 9 array would contain valid 21 x 8 and 21 x 7 arrays, so these are needed first.

| Run | Time | What it gave |
|---|---|---|
| 7 columns, plain, 3,000,000 moves, 72 seeds | 19 s | 43 of 72 at 0 |
| 7 columns, every order-2 type, 15,000 moves, 4 seeds each; then the best 16, 150,000 moves | 32 s | None at 0 in the second stage; lowest 1 |
| 7 columns, every order-3 type, 20,000 moves, 4 seeds each; then the best 16, 200,000 moves | 48 s | Two types reached 0 |
| 8 columns, plain, 3,000,000 moves, 72 seeds | 25 s | None at 0; lowest 7 |
| 8 columns, plain, 10,000,000 moves, 12 seeds | 53 s | None at 0; lowest 7 |
| 8 columns, every order-2 type, 15,000 moves, 4 seeds each; then the best 16, 150,000 moves | 40 s | Lowest 8 in the second stage |
| 8 columns, every order-3 type, 20,000 moves, 6 seeds each; then the best 20, 200,000 moves | 73 s | Lowest 6 in the second stage |
| 8 columns, order 3, `3i,3i,1i,1t` with `3x6,1x3`, 1,000,000 moves, 24 seeds | 48 s | None at 0; lowest 6 (6 of 24 runs) |

### Exact extension of 21-row arrays

`search/extend.py` makes a valid array with few columns by annealing, then finds every column that can
be added and the largest compatible set of them. For each starting array the answer is exact; the
starting arrays are only a sample. "Classes" are told apart by an invariant, so there are at least that
many inequivalent arrays.

| Starting arrays | Time | Arrays | Classes | Most columns reached |
|---|---|---|---|---|
| 5 columns, plain | 97 s | 2,080 | 2,080 | 6 (351 arrays; the other 1,729 could not be extended) |
| 6 columns, plain | 50 s | 512 | 512 | 6 (none could be extended) |
| 7 columns, plain | 53 s | 29 | 28 | 7 (none could be extended) |
| 7 columns, order 3, `3i,3i,1t` with `3x7` | 51 s | 29 | 4 | 7 (none could be extended) |
| 7 columns, order 3, `3i,3i,1i` with `3x6,1x3` | 57 s | 21 | 1 | 7 (none could be extended) |

The first version named the symbols of a found column in the wrong order. `search/selftest.py` caught
it. The table is from runs after the fix. Runs before it (840 arrays with 6 columns, 47 with 7) also
found no extension; their checkpoints were deleted.

### What this suggests

Not one valid 21 x 8 array was found, and 21 x 9 stayed at cost 14 or more, while the same program finds
22 x 9 arrays in seconds once the right symmetry is forced. This is a hint that 21 rows may be impossible
or very rare, **not a proof**: short, untuned runs cannot rule out an array, plain annealing also misses
the 22-row arrays that do exist, and the extension search covers only the sampled starting arrays.

Not tried: larger symmetry groups, tabu search, an exhaustive search of one symmetry type, and a
complete classification of 21-row arrays by columns.

## Checks

- `python -I -B problems/covering-arrays/test_check.py`: passes (`Ran 16 tests in 33.153s`, `OK`; other
  searches were running).
- `python -I -B problems/covering-arrays/work/CA-t2-k9-v4/search/selftest.py`: `OK`. The extension
  search agrees with brute force on 4 small tables, and finds again every column removed from three
  22 x 9 and two 21 x 7 arrays.

Not run, as the task says: the JavaScript checks (CI runs them) and `problems/verify_all.py`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
