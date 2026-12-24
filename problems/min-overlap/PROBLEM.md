# Upper bounds for the minimum overlap problem

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** an analytic constant bounded by an explicit function, computed in exact arithmetic.
**Expected length:** hours to days (optimisation over step functions with thousands of steps;
every smaller value is progress).

## Statement (verbatim)

> QUOTE PENDING. The owner pastes, at admission, the exact sentences that state the minimum
> overlap problem and its limit constant, and the sentence of the published result that bounds
> the constant above by M(h) for every admissible h (see below), from the sources below. Nobody
> else writes this section, and the working agent never edits it.

| Field | Value |
|---|---|
| Source | <https://en.wikipedia.org/wiki/Minimum_overlap_problem> for the statement; the paper that gives the bound by step functions, "The minimum overlap problem revisited", arXiv 1609.08000 (**identifier to confirm**) |
| Licence | Wikipedia: CC BY-SA 4.0, not on the MIT import list, so **to confirm**. arXiv paper: **licence to confirm** (arXiv licences vary by paper). |
| Retrieved | pending |

## What the checker decides (our wording, MIT)

Cut [0, 2] into `steps` cells of width w = 2/steps and let h be a_i / D on cell i, with integers
0 <= a_i <= D, where D is `denominator`. Require the integral of h over [0, 2] to be 1. Let

    M(h) = sup over real k of the integral over [0, 2] of (1 - h(x)) h(x + k) dx,

with h = 0 outside [0, 2]. `check.py` computes M(h) exactly (it is linear in k between multiples
of w, so the supremum is attained at one of them) and passes only if it equals the `bound`
header. A pass proves the value of M(h) for that h, exactly.

**What links this to the problem is the cited result, not the checker.** The owner's quotation
must include the theorem that the minimum overlap constant is at most M(h) for every such h (or
the exact form the source gives, if its normalisation differs: then this checker's formula is
checked against it by a person before admission). If the source's form differs and cannot be
matched, this problem is not admitted.

## Instances and what counts as progress

One file, `work/results/best.txt`, holding the h with the smallest M(h) found. Progress is a
passing file with a smaller bound than the one on the default branch. Every pass is a rigorous
upper bound (given the cited result), so a run that does not reach the literature still leaves
a checked number.

## Reference values (all to confirm)

Recalled and **not confirmed**: the constant lies between about 0.379005 and about 0.380927
(published 2016), and an upper bound near 0.380924 was reported in 2025. The owner copies the
current values here at admission. The working agent is not told whether its result is new.

## Result file

```
problem: min-overlap
steps: 20
denominator: 10
bound: 99/250

3 3 2 4 5 4 4 8 8 9 9 8 8 4 4 5 4 2 3 3
```

`bound` is M(h) as a fraction in lowest terms. ASCII; up to 1,000,000 steps; denominator below
10^12; file up to 8 MiB.

## Checker

`python -I -B check.py <result-file>`: exit 0 and `PASS min-overlap steps=<m> denominator=<D>
bound=<p/q> ceil9=<p/q rounded up to 9 decimals>`; exit 1 and `FAIL min-overlap <reason>` (wrong
integral, or the exact M(h)); exit 2 and `ERROR min-overlap <reason>`. Tests: `python -I -B -m
unittest discover -s problems/min-overlap` (known good, known bad, 13 tampered variants, and
agreement with a direct fraction sum on 40 random step functions).

## Working rules

As `docs/problem-batch.md`: write only under `work/`; never edit this file, `check.py`,
`test_check.py` or `examples/`.
