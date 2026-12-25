# 2x2x3-Z: notes

## Resume point

**The goal is met; nothing is left to continue.** `results/2x2x3-Z.txt` holds an 11-product
integer scheme for multiplying a 2 x 2 matrix by a 2 x 3 matrix. The checker, run from the
repository root as

```
python -I -B problems/matmul-rank/check.py problems/matmul-rank/work/2x2x3-Z/results/2x2x3-Z.txt
```

exits 0 and prints:

```
PASS matmul-rank 2x2x3-Z MATCHES 11
```

This is a calibration instance. 11 was already the known optimum (`instances.tsv`), so this run
only reproduces a known value. The point is to show the search method works.

Checkpoint: `state/checkpoint.json` (best scheme so far, rank 11; next seed 1; a log of each
seed run). The command that continues from it, from the repository root:

```
python -I -B problems/matmul-rank/work/2x2x3-Z/search/flipgraph.py
```

With the default `--target 11` it runs one more seed (the next one in the checkpoint), logs it,
and stops. It replaces the result file only if it finds fewer than 11 products, which the
value in `instances.tsv` (the optimum) rules out. To repeat the original run, delete `state/checkpoint.json` first.
Seed 0 then gives the same certificate, byte for byte. I checked this by rerunning it on
Python 3.14.11, after a later edit that only removed unused lines and rewrote comments in
`search/flipgraph.py`.

## What was tried

One approach: `search/flipgraph.py` (Python standard library only), a random walk on the flip
graph of matrix multiplication schemes. I re-implemented the method from its published
description (Kauers and Moosbauer, "Flip graphs for matrix multiplication", 2022). No scheme from
any source was used, and the walk starts from the naive 12-product scheme.

- **Flip:** two terms that share a factor (up to sign) in the same slot are rewritten as
  `a(x)b1(x)c1 + a(x)b2(x)c2 = a(x)(b1 ± b2)(x)c1 + a(x)b2(x)(c2 ∓ c1)`. This keeps the tensor
  and the number of terms the same.
- **Reduction:** two terms that share two factors (up to sign) are merged into one, and a term
  with a zero factor is dropped. This lowers the rank.
- **Plus move:** after 5,000 steps with no improvement, one term is split in two (rank + 1) to
  get off a plateau.
- Coefficients are capped at absolute value 1 (`--cap 1`). Every improved scheme is checked
  inside the program by full tensor expansion before it is kept.

| Run | Settings | Time | Outcome |
|---|---|---|---|
| Seed 0 (the run whose output is the result file) | `--cap 1 --plateau 5000`, at most 200,000 steps | about 0.5 s, 12,437 steps | 12 → 11 products; checker line above |
| Seeds 0 to 49, in a scratch copy outside the repository (a robustness check, nothing kept) | same | 29 s in total | all 50 seeds reached 11; steps to reach it: min 102, median 13,676, max 86,403 |

Nothing below 11 was looked for, because `instances.tsv` gives 11 as the exact value for this format.

## Checker tests

```
python -I -B problems/matmul-rank/test_check.py
```

Result: `Ran 16 tests in 7.526s` / `OK` (exit 0).

## Review

This work was AI-assisted (an AI agent, Claude, working in the platform's sandbox). It is not to
be merged until a person has run `problems/verify_all.py` from the default branch. The search
code and the checkpoint are not evidence. Only the result file, judged by the default branch's
checker, counts.
