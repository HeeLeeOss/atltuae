# Longer Schur and weak Schur colourings

**State:** proposed for the second wave, not admitted. The owner admits it by merging it
(`docs/problem-batch.md`, *Second wave, proposed*).
**Kind:** certificate search over colourings of integers.
**Instances:** 9 tasks, from `instances.tsv`: 2 calibration (exact values), 7 open. One more row,
`S-3`, is the shipped example and has no task.

## Statement

In our words: colour the integers 1 to n with k colours so that no colour contains two numbers
together with their sum. S(k) is the largest n for which that can be done when the two numbers may
be the same one (so x and 2x may not share a colour). WS(k), the weak form, is the largest n when
only two different numbers count.

> "The Schur number $S(k)$ is the largest number $n$ such that the integers $1$ to $n$ can be
> colored with $k$ colors with no monochromatic solution to $x + y = z$."
>
> "The weak Schur number $WS(k)$ is the largest number $n$ such that the integers $1$ to $n$ can be
> colored with $k$ colors with no monochromatic solution to $x + y = z$ with $x \neq y$."

| Field | Value |
|---|---|
| Quotation from | Leaps in Bounds, "Schur numbers" and "Weak Schur numbers", <https://leapsinbounds.org/families/schur/> |
| Licence | MIT (<https://github.com/daniel-munro/leaps-in-bounds/blob/main/LICENSE>) |
| Values from | Leaps in Bounds (above, and <https://leapsinbounds.org/families/weak-schur/>). Some sources, Wikipedia among them, define S(k) as one more than this: do not mix the two |
| Retrieved | 2026-12-25 |

## What the checker decides

No colour holds x, y and x + y (with x and y different, for the weak form). A pass proves
S(k) >= n or WS(k) >= n; the PASS line compares n with `instances.tsv`: `IMPROVES`
(open instances only), `MATCHES` or `REACHES`; a valid file short of it is `VALID-BELOW`, which is
not a pass.

## Instances and their status (read 2026-12-25)

| Colours | 5 | 6 | 7 | 8 |
|---|---|---|---|---|
| S, longest published | (settled) | 545 | 1,778 | 5,845 |
| S, upper bound | | 1,836 | 12,853 | 102,880 |
| WS, longest published | 207 | 650 | 2,182 | 7,114 |
| WS, upper bound | 649 | 3,911 | 27,397 | 219,199 |

- **Calibration, exact:** S(4) = 44, WS(4) = 66.
- **These values rest on one maintained source**, and several moved in November and December 2026
  (S(6) from 538 to 545 on 2026-12-12). Older papers are behind.
- **A published rule:** Corollary 3.2 of "New lower bounds for Schur and weak Schur numbers",
  arXiv 2112.03175 v2, <https://arxiv.org/abs/2112.03175> (arXiv licence, cited only; read
  2026-12-25), bounds WS(n + k) from below by S(k) and WS(n). With n = 1 and WS(1) = 2 it gives, by
  our arithmetic, WS(k + 1) >= 4 S(k) + 2. The published WS(7) and WS(8) equal what this gives from
  the published S(6) and S(7): 4 x 545 + 2 = 2,182 and 4 x 1,778 + 2 = 7,114.
- **Left out:** S(5) = 160, settled but not small, and nine or more colours, where the published
  values mostly come from such rules.

## Result file

File name: `S-<k>.txt` or `WS-<k>.txt`, in `work/<that name>/results/`.

```
problem: schur-partitions
variant: schur
colours: 2
n: 4

0110
```

`variant` is `schur` for S and `weak-schur` for WS. The body is `n` digits; digit i is the colour
of the integer i (colours 0 to k-1); spaces and line breaks in the body are ignored. Printable ASCII
only. **Limits:** up to 10 colours, n up to 200,000; file up to 8 MiB.

## Checker

`python -I -B check.py <file>`: exit 0 and `PASS schur-partitions <instance> IMPROVES <old> ->
<new>` / `MATCHES <value>` / `REACHES <value> (this file: <new>)`; exit 3 and
`VALID-BELOW schur-partitions <instance> <value> (this file: <new>)`, not a pass; exit 1 and `FAIL ...`
(names two numbers and their sum in one colour); exit 2 and `ERROR ...`. Tests:
`python -I -B problems/schur-partitions/test_check.py`.

## Working rules

As `docs/problem-batch.md`: write only under `work/<instance>/`; never edit this file,
`instances.tsv`, `check.py`, `test_check.py` or `examples/`.
