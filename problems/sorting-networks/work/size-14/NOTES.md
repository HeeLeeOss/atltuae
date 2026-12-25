# size-14: notes

## Resume point

**The goal is not met.** No network with fewer than 51 comparators was found, so the first
acceptance criterion (a `PASS ... IMPROVES 51 -> ...` line) is not met, and this task is not done.

The best network kept, `results/size-14.txt`, has 51 comparators (depth 12). This only equals the
best published value. Run from the repository root,

```
python -I -B problems/sorting-networks/check.py problems/sorting-networks/work/size-14/results/size-14.txt
```

exits 0 and prints:

```
PASS sorting-networks size-14 MATCHES 51
```

That is not an improvement. An earlier 52-comparator network, kept in commit 40a0797 of this
branch, got `VALID-BELOW sorting-networks size-14 51 (this file: 52)` (exit 3) and was replaced.

Checkpoint: `state/beam.json`. It holds the best network so far (51 comparators) and every beam
job run, with its options, size found and time. The command that continues, from the repository
root (each job is `PREFIX:BEAM:SYMMETRIC:SEED`; pick seeds not yet listed in the checkpoint):

```
python -I -B problems/sorting-networks/work/size-14/search/beam.py --jobs cube0-1:3000:0:5,cube0-1:3000:0:6,cube0-1:3000:0:7,cube0-1:3000:0:8 --workers 4 --exact 16 --nodes 3000
```

It adds its jobs to `state/beam.json` and rewrites `results/size-14.txt` only if it finds fewer
than 51 comparators. Keep the total of beam widths across workers at about 25,000 or less on a
15 GB machine (see the out-of-memory note below).

## What was tried

All work was done with Python 3.14.11 (standard library only) on 24 cores and 15 GB, in one launch
of about one hour, on 2026-12-25. No published network was looked up or copied, and the network
was not used. The prefixes are the standard hypercube ("Green filter") layers, built in code.

### 1. Random completion with local search (`search/hunt.py`)

After a fixed prefix, comparators are added at random among the useful ones, optionally with the
mirror comparator, and an exact search finishes once few vectors remain; a local search would then
re-complete random starts of the best network. Only the completion step was measured (10 s per
setting, one core, imported from a scratch folder). Its own loop was never run, so it has no
checkpoint.

| Setting (prefix: green4, 24 comparators) | Time | Best of the completions |
|---|---|---|
| Random, no mirror, exact finish at 0/8/12/20 vectors | 4 x 10 s | 62 to 66 comparators |
| Random, with mirror, same exact settings | 4 x 10 s | 59 to 64 comparators |

Too weak to pursue. A scratch greedy test (not in the folder: choose the comparator that leaves the
fewest distinct unsorted vectors, with some randomness) reached 53 in 15 s per setting, which led
to the beam search.

### 2. Beam search (`search/beam.py`)

A state is the set of distinct unsorted 0-1 vectors left after the comparators so far. States are
kept in buckets by comparator count; each bucket is cut to the `BEAM` states with the fewest
vectors and each kept state is extended by every useful comparator (with `SYMMETRIC` 1, a
comparator and its mirror image together). With `--exact K`, states with at most K vectors also
get an exact depth-first search for a completion shorter than the best found. Prefixes:

- `green4`, `green3`, `green2`: the first 4, 3 or 2 hypercube layers on 16 channels with channels
  0 and 15 removed (24, 18, 12 comparators; 151, 346, 885 unsorted vectors left).
- `cubeX-Y`: all 4 hypercube layers with channels X and Y removed (`cube0-15` is `green4`).
  `cube0-1` has 25 comparators and leaves 133 vectors.
- `mirror1`: the layer (i, 13 - i), 7 comparators, 2,172 vectors left.

Every job's network was re-checked on all 2^14 inputs inside the program. The times are wall-clock
per job, with jobs running in parallel.

| Batch | Jobs (prefix: beam widths, symmetric?) | Wall time | Best size per prefix |
|---|---|---|---|
| 1, no exact finish, 16 workers | green4: 300 to 10,000, both; green3: 300 to 3,000, both; green2: 300, 1,000, symmetric; mirror1: 100, 300, symmetric | 2 min 50 s | green4 52; green3 52; green2 53; mirror1 54 |
| 2, `--exact 16 --nodes 3000`, 20 jobs | cube0-15, cube7-8, cube3-12: 52; cube1-14, cube6-9, cube5-10: 55 (all 1,000, symmetric, 2 seeds); cube0-1: **51** (1,000 and 3,000, not symmetric); cube0-3: 52; cube0-7: 52 to 53; cube1-2: 55 | 3 min 51 s | **51** (cube0-1, beam 1,000, seed 0): the network in `results/` |
| 3, `--exact 24 --nodes 5000`, 23 jobs incl. one beam of 10,000 and eight of 3,000 | cube0-1 and others | about 11 min, stopped | **Nothing**: the machine ran out of memory, the kernel killed workers and the pool hung. No job finished; nothing was written to the checkpoint |
| 4, `--exact 16 --nodes 3000`, 21 workers, after the memory fix | cube0-1: 1,000 with seeds 0 to 11, 3,000 with seeds 1 to 4; cube1-3, cube1-7, cube1-6, cube2-3, cube0-2: 1,000 (none symmetric) | 2 min 51 s | cube0-1: 51 in all 16 jobs; cube0-2: 51; cube1-3: 52; cube2-3: 52; cube1-7: 53; cube1-6: 55 |

The memory fix (after batch 3) trims each future bucket to 2 x beam once it passes 4 x beam,
instead of 10 x beam once past 40 x beam, and clears the exact search's memo past 200,000
entries. Batch 4 shows the job that gave the kept network (`cube0-1:1000:0:0`) still reaches 51
after the change, but the network kept was made before it and was not re-checked byte for byte.

In all, 57 beam jobs finished (about 88 CPU-minutes, from the checkpoint). The smallest size any
job found is 51; none found 50.

### What this suggests, and what was not tried

- Mirror symmetry helped a little on green4 (52 with it at every width from 300; without it, 53
  at 1,000 and 52 at 3,000), but the 51s all came from asymmetric prefixes (cube0-1, cube0-2)
  searched without it.
- Wider beams did not lower the size: on cube0-1 widths 1,000 and 3,000 both stop at 51, and on
  green4 widths 300 to 10,000 all stop at 52. The beam's score (fewest distinct vectors) may be
  the limit, not the width.
- Not tried: other scores (for example adding the lower bound used by the exact search); prefixes
  other than hypercube layers; mutating the prefix of the 51-comparator network; a longer exact
  finish (batch 3 tried it and failed for memory, not for the method). Pure Python is slow for this;
  the best published value has been searched far harder with compiled programs, so no result was
  expected within one launch.

## Checks

`python -I -B problems/sorting-networks/test_check.py`: passes (`Ran 16 tests in 17.354s`, `OK`).

Not run, as the task says: the JavaScript checks (CI runs them) and `problems/verify_all.py`.

## Before merging

This work was AI-assisted. It is not to be merged until a person has run `problems/verify_all.py`
from the default branch.
