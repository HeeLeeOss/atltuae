# Upper bounds for the minimum overlap problem (calibration)

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** an analytic constant bounded by an explicit step function, computed in exact arithmetic.
**Instances:** 4 tasks, from `instances.tsv`: 3 calibration (reproduce published values), 1 open. One
more row, `example-20`, is the shipped example and has no task.

**This is mainly a calibration problem. A record is not expected.** The upper bound is now improved
in the ninth decimal and beyond, several times a week, by searches on GPUs with witnesses of
thousands to millions of steps. A standard-library Python search in a one-hour launch is very
unlikely to beat it. What it can do is reproduce published values with an independent rational
witness, which tests the search and the checker.

## Statement

In our words: split {1, ..., 2n} into two sets A and B of n elements each; for each integer k let
M_k count the pairs (a, b) in A x B with a - b = k; let M(n) be the least, over all such splits, of
the largest M_k; the limit mu of M(n)/n exists and is the minimum overlap constant. A published
theorem gives mu as the infimum, over functions h on [0, 2] with values in [0, 1] and integral 1,
of the largest over k of the integral of h(x)(1 - h(x + k)) dx, so every such step function gives
an upper bound for mu.

> "Equivalently, $\mu$ is the infimum, over functions $h: [0, 2] \to [0, 1]$ with $\int h = 1$, of
> $\max_s \int h(t)\,(1 - h(t + s))\,dt$, with $1 - h$ taken as $0$ outside $[0, 2]$, and upper
> bounds come from step functions."

| Field | Value |
|---|---|
| Quotation from | Leaps in Bounds, "Erdos minimum overlap problem", <https://leapsinbounds.org> (MIT) |
| Problem stated in | "Erdos' minimum overlap problem", arXiv 2201.05704 (14 Jan 2022), CC BY 4.0 |
| Theorem for step functions on [0, 2] | "The minimum overlap problem revisited", arXiv 1609.08000 (23 Sep 2016), which attributes it to earlier work. arXiv's non-exclusive licence: cited, not quoted here |
| Values from | Optimization problems, constant 1b, <https://teorth.github.io/optimizationproblems/constants/1b.html> (Apache-2.0, updated daily) |
| Retrieved | 2026-12-24 |

**The formula matches.** The checker integrates (1 - h(x)) h(x + k) over x in [0, 2]; replacing k
by -k gives the quoted form, with h taken as 0 outside [0, 2]. The 51-step function printed in
arXiv 1609.08000, entered with rounded heights and its integral restored exactly, was run through
this checker by the source review and gave 0.380926854 (the paper prints 0.3809268534...). A person
should repeat that check before admission.

## What the checker decides

h integrates to exactly 1, and the `bound` header is exactly M(h). It proves the value M(h); its
meaning as an upper bound for mu rests on the theorem above, not on the checker. Every PASS line
ends `; certifies only the computed M(h)` for that reason. M(h) is rounded up to the published
value's number of decimals and compared. For the calibration rows, whose values better ones have
replaced, at least as good is `REACHES`, never `IMPROVES`. For `record`, below it is `IMPROVES` and
equal is `MATCHES`. A valid but weaker bound is `VALID-BELOW`, which is not a pass.

## Instances and their status (read 2026-12-24)

| Instance | Value to reach | What it is |
|---|---|---|
| `cal-2016` | 0.380927 | The 2016 bound (arXiv 1609.08000, 51 steps). Calibration |
| `cal-2025` | 0.380924 | A bound reported in 2025. Calibration |
| `cal-2026-01` | 0.380876 | The January 2026 bound (arXiv 2601.16175, 600 steps). Calibration |
| `record` | 0.3808548363 | The best accepted upper bound on the table above. Open; a record is not expected |

The best accepted lower bound is 0.38063623 (December 2026, with a Lean proof); the constant is
unknown. These values change weekly.

## Result file

File name: `<instance>.txt`, in `work/<instance>/results/`.

```
problem: min-overlap
steps: 20
denominator: 10
bound: 99/250

3 3 2 4 5 4 4 8 8 9 9 8 8 4 4 5 4 2 3 3
```

`bound` is M(h) as a fraction in lowest terms. Printable ASCII only. **Limits:** up to 1,000,000
steps; denominator below 10^12; file up to 8 MiB (a published witness of 438,272 steps with
12-digit heights is about 5.7 MB: inside the file limit, over the 5 MB checkpoint limit).

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS min-overlap <instance> IMPROVES <old> -> <new>` /
`MATCHES <value>` / `REACHES <value> (this file: <new>)`, each ending `; certifies only the computed
M(h)`; exit 3 and `VALID-BELOW min-overlap <instance> <value> (this file: <new>)`, not a pass; exit 1 and `FAIL ...` (integral not
1, or the header is not M(h)); exit 2 and `ERROR ...`. Tests:
`python -I -B problems/min-overlap/test_check.py`.

## Working rules

As `docs/problem-batch.md`: write only under `work/<instance>/`; never edit this file,
`instances.tsv`, `check.py`, `test_check.py` or `examples/`.
