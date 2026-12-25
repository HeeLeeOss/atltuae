# Longer snakes and coils in the hypercube

**State:** proposed for the second wave, not admitted. The owner admits it by merging it
(`docs/problem-batch.md`, *Second wave, proposed*).
**Kind:** graph certificate: an induced path or an induced cycle.
**Instances:** 12 tasks, from `instances.tsv`: 2 calibration (exact values), 10 open. One more row,
`snake-5`, is the shipped example and has no task.

## Statement

In our words: the vertices of the d-dimensional hypercube are the d-bit numbers, and two are
neighbours when they differ in one bit. A snake is a path in which no two vertices are neighbours
except the ones that follow each other on the path. A coil is a closed path with the same property.
The length is the number of edges, and the aim is the longest.

> "A snake in the $n$-dimensional hypercube is an induced path: a path whose vertices are adjacent
> only when they're consecutive on the path."
>
> "A coil in the $n$-dimensional hypercube is an induced cycle: a cycle whose vertices are adjacent
> only when they're consecutive around the cycle."

| Field | Value |
|---|---|
| Quotation from | Leaps in Bounds, "Snake-in-the-box" and "Coil-in-the-box", <https://leapsinbounds.org/families/snake-in-the-box/> |
| Licence | MIT (<https://github.com/daniel-munro/leaps-in-bounds/blob/main/LICENSE>) |
| Values from | Leaps in Bounds (above, and <https://leapsinbounds.org/families/coil-in-the-box/>), and the records page <https://www.minortriad.com/snake/>. **The records page states no licence:** its lengths are cited, no sequence is copied |
| Also read | "New Snake-in-the-Box Records via Snakepit Surgery and Learned Construction", arXiv 2607.15270 (abstract; CC BY 4.0), which reports the snake of length 191 in dimension 9 |
| Retrieved | 2026-12-25 |

## What the checker decides

It walks the transitions from vertex 0, and requires that no vertex repeats, that a coil comes back
to vertex 0 with its last transition, and that no two vertices are neighbours unless they are
consecutive. A pass proves that a snake (or coil) of that length exists in that dimension; the PASS
line compares the length with `instances.tsv`: `IMPROVES`
(open instances only), `MATCHES` or `REACHES`; a valid file short of it is `VALID-BELOW`, which is
not a pass.

## Instances and their status (read 2026-12-25)

| Dimension | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|
| Snake, longest published | 191 | 379 | 750 | 1,496 | 2,986 |
| Snake, upper bound | 240 | 495 | 990 | 1,986 | 3,979 |
| Coil, longest published | 192 | 374 | 740 | 1,480 | 2,956 |
| Coil, upper bound | 246 | 494 | 990 | 1,984 | 3,978 |

- **Calibration, exact:** snake and coil in dimension 6, both 26.
- **The sources disagree on coils 12 and 13.** 1,480 and 2,956 come from Leaps in Bounds alone, which
  raised them on 2026-12-24; the records page still shows 1,468 and 2,932. The higher values are
  used: Leaps in Bounds publishes a coil for each, and this checker passes both. Compare both
  sources again on the day of admission.
- **These values move weekly.** Snakes in dimensions 12 and 13 moved on 2026-12-22. Wikipedia and the
  OEIS comments are behind both sources.
- **Left out:** dimensions 7 and 8, which are settled (the source's search notes report no quick
  success in dimension 7), and 14 and up, where the published values mostly started from constructions.
- The source's notes say that the values for dimensions 10 to 13 were found by extending and
  rerouting earlier long snakes, not by searching from nothing. An honest `VALID-BELOW` is the
  likely end of a launch.

## Result file

File name: `snake-<d>.txt` or `coil-<d>.txt`, in `work/<that name>/results/`.

```
problem: snakes-and-coils
shape: snake
dimension: 3
length: 4

0 1 2 0
```

The body is one line: the bit (0 to d-1) that changes at each step, separated by single spaces,
starting from vertex 0. A coil lists its closing step too. Printable ASCII only. **Limits:**
dimension 2 to 16; file up to 8 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS snakes-and-coils <instance> IMPROVES <old> ->
<new>` / `MATCHES <value>` / `REACHES <value> (this file: <new>)`; exit 3 and
`VALID-BELOW snakes-and-coils <instance> <value> (this file: <new>)`, not a pass; exit 1 and `FAIL ...`
(names the steps that clash); exit 2 and `ERROR ...`. Tests:
`python -I -B problems/snakes-and-coils/test_check.py`.

## Working rules

As `docs/problem-batch.md`: write only under `work/<instance>/`; never edit this file,
`instances.tsv`, `check.py`, `test_check.py` or `examples/`.
