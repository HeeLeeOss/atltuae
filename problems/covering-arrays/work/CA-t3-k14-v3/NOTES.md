# CA-t3-k14-v3: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/CA-t3-k14-v3.txt` has 45 rows, and
`python -I -B problems/covering-arrays/check.py problems/covering-arrays/work/CA-t3-k14-v3/results/CA-t3-k14-v3.txt`
exits 0 and prints:

```
PASS covering-arrays CA-t3-k14-v3 MATCHES 45
```

This is a calibration instance: 45 was already the known optimum, and this only reproduces it.

Checkpoint: `state/starter.txt` (next word 42 of 42, so the search is complete). The command that
continues from it, from the repository root:

```
python -I -B problems/covering-arrays/work/CA-t3-k14-v3/search/starter.py
```

It finds no work left and ends at once. Add `--fresh` to repeat the whole search; it writes the
same certificate again.

## What was tried

One approach, which succeeded on its first run: an exhaustive search over arrays with a prescribed
symmetry (`search/starter.py`, Python standard library, one process, no randomness), run with
Python 3.14.11.

- **Symbols.** 45 = 3 + 6 x 7. The array is the 3 constant rows plus the images of a 7 x 14
  starter array under all 6 permutations of the symbols. It covers every triple of columns exactly
  when the 7 starter rows show, on each triple, all four patterns aab, aba, baa and abc.
- **Rows and columns.** The starter is two 7 x 7 circulant blocks side by side, so it is fixed by
  two words p and q of length 7: 3^14 = 4,782,969 pairs. The 364 triples of columns fall into 52
  classes under the 7-cycle, and one of each is tested.
- **Order.** Words that already fail inside their own block are dropped first, then all pairs of
  the remaining words are tried.

| Run | Time | What it gave |
|---|---|---|
| The search, complete | under 0.1 s | 42 of 2,187 words are good alone; 588 of their 1,764 pairs give a covering array. The first, p = 0010112 and q = 0020221, is the certificate |
| The same from an empty checkpoint, in a scratch folder | under 0.1 s | The identical certificate and checkpoint |

The 588 pairs are not all different in substance: shifting a word or renaming the symbols gives
another pair in the count. They were not sorted into classes.

Building covering arrays from a starter and a group acting on the symbols is a known technique,
used here from general knowledge. No published array was looked up or copied, and the network was
not used. Choosing 6 x 7 and two circulant blocks was a guess from the numbers 45 and 14.

No other approach was tried, annealing included. The speed comes from this cell fitting the shape
so well, and says little about cells whose sizes do not.

## Checks

`python -I -B problems/covering-arrays/test_check.py` passes: `Ran 16 tests in 5.250s`, `OK`.

Not run, as the task says: the JavaScript checks (CI runs them) and `problems/verify_all.py`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
