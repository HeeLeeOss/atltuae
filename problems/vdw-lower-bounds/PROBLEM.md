# Lower bounds for van der Waerden numbers

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** certificate search over colourings of integers. **Expected length:** days, without end
(each larger `n` is harder; every instance in the queue below can absorb any amount of search).

## Statement (verbatim)

> QUOTE PENDING. The owner pastes the exact sentence or sentences that define the van der Waerden
> number W(r, k) from the source below, at admission. Nobody else writes this section, and the
> working agent never edits it.

| Field | Value |
|---|---|
| Source | <https://en.wikipedia.org/wiki/Van_der_Waerden_number> |
| Licence | CC BY-SA 4.0 (Wikipedia's text licence). It is not on the list of inputs an MIT repository may build on; whether a one-paragraph quotation with attribution is acceptable here is **to confirm** by the owner. If not, quote a source under CC BY 4.0, CC0 or public domain instead. |
| Retrieved | pending (the owner records the date with the quotation) |

## What the checker decides (our wording, MIT)

W(r, k) is the least N such that every colouring of 1, 2, ..., N with r colours has k terms
a, a+d, ..., a+(k-1)d (d >= 1) all of one colour. A result file gives `n` and a colouring of
1..n with `colours` colours. `check.py` tries every difference d and every start a, and passes
only if no progression of `ap-length` terms is monochromatic. A pass proves
W(colours, ap-length) >= n + 1. Nothing else is claimed.

## Instances and what counts as progress

One result file per instance (r, k), at `work/results/W-<r>-<k>.txt`, holding the largest `n`
found so far. Progress on an instance is a passing file with a larger `n` than the one on the
default branch. Suggested queue, in order: (2,7), (2,8), (3,5), (4,4), (5,3), (6,3), (2,9),
(3,6), (2,10). The agent may add other instances within the checker's limits.

Matching a published lower bound is worth keeping: it is an independent, checkable witness.
Exceeding one would be new only if the published value is current, which a person confirms.

## Reference values (all to confirm)

Exact values reported in the source above, recalled here and **not confirmed**: W(2,3) = 9,
W(2,4) = 35, W(2,5) = 178, W(2,6) = 1132, W(3,3) = 27, W(3,4) = 293, W(4,3) = 76. The current
best lower bounds for the open instances are in the source's table; the owner copies them here
at admission. The working agent is not told any instance is open or unsolved.

## Result file

```
problem: vdw-lower-bounds
colours: 2
ap-length: 4
n: 34

1010001110100100011101001000111010
```

The body is `n` digits, digit i giving the colour of the integer i (0-based colours); spaces and
line breaks inside the body are ignored. ASCII only. Limits: 2 to 10 colours, `ap-length` 3 to
64, `n` up to 1,000,000, file up to 8 MiB.

## Checker

`python -I -B check.py <result-file>`: exit 0 and `PASS vdw-lower-bounds colours=<r> ap-length=<k>
n=<n> bound=W(<r>,<k>)>=<n+1>`; exit 1 and `FAIL vdw-lower-bounds <reason>`; exit 2 and
`ERROR vdw-lower-bounds <reason>`. Exactly one line on stdout. Method: for each colour a bit
mask of positions; a progression with difference d exists exactly when the AND of the mask
shifted by 0, d, ..., (k-1)d is non-zero. Tests: `python -I -B -m unittest discover -s
problems/vdw-lower-bounds` (known good, known bad, 13 tampered variants, and agreement with a
naive search on 60 random colourings).

## Working rules

As `docs/problem-batch.md`, *What the working agent may change*: write only under `work/`;
never edit this file, `check.py`, `test_check.py` or `examples/`. Search code goes in
`work/search/`, checkpoints in `work/state/`, the log and resume point in `work/NOTES.md`.
