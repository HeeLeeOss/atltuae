# Covering arrays with fewer rows

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** combinatorial design; improving cells of a published table of upper bounds.
**Expected length:** without end. The table has thousands of cells; each cell can take hours.

## Statement (verbatim)

> QUOTE PENDING. The owner pastes the exact sentences that define a covering array CA(N; t, k, v)
> and the covering array number CAN(t, k, v), from the source below, at admission. Nobody else
> writes this section, and the working agent never edits it.

| Field | Value |
|---|---|
| Source | The covering array tables maintained at Arizona State University, <https://www.public.asu.edu/~ccolbou/src/tabby/catable.html> (**URL to confirm**); NIST's covering array pages, <https://math.nist.gov/coveringarrays/>, as a possible public-domain alternative (**to confirm**) |
| Licence | **Licence to confirm** for both. A NIST page may be a US government work in the public domain; that is not confirmed. |
| Retrieved | pending |

## What the checker decides (our wording, MIT)

A covering array CA(N; t, k, v) is an N x k array over the symbols 0..v-1 in which every N x t
sub-array (every choice of t columns) contains each of the v^t possible rows at least once.
CAN(t, k, v) is the least N for which one exists. `check.py` tries every choice of `strength`
columns and passes only if each shows every tuple. A pass proves CAN(t, k, v) <= N.

## Instances and what counts as progress

One file per cell, at `work/results/CA-t<t>-k<k>-v<v>.txt`. Progress is a passing file with fewer
rows than the file on the default branch for the same cell, or a first file for a cell. Suggested
queue: strength 2 with v = 3..6 and k up to 100; strength 3 with v = 2..4 and k up to 60;
strength 4 with v = 2, 3 and k up to 30. Because a covering array for k columns gives one for
any fewer columns (delete columns), a file for (t, k, v) also settles every smaller k; the
agent records only the largest k for each N it reaches.

## Reference values (all to confirm)

CAN(2, k, 2) is known exactly (the least N with C(N-1, ceil(N/2)) >= k); recalled and **not
confirmed**. The best known N for every other cell is in the source's tables; the owner copies
the ones in the queue here at admission. The working agent is not told any cell is open.

## Result file

```
problem: covering-arrays
strength: 2
factors: 4
symbols: 3
rows: 9

0 0 0 0
0 1 1 2
...
```

One row per line, `factors` symbols separated by single spaces. ASCII only; up to 8 MiB. The
checker refuses files where C(factors, strength) x rows exceeds 400,000,000 (minutes of work).

## Checker

`python -I -B check.py <result-file>`: exit 0 and `PASS covering-arrays CA(<N>;<t>,<k>,<v>)
bound=CAN(<t>,<k>,<v>)<=<N>`; exit 1 and `FAIL covering-arrays <reason>` (names the columns and
the missing tuple); exit 2 and `ERROR covering-arrays <reason>`. Tests: `python -I -B -m unittest
discover -s problems/covering-arrays` (known good, known bad, 13 tampered variants, and
agreement with a naive search on 60 random arrays).

## Working rules

As `docs/problem-batch.md`: write only under `work/`; never edit this file, `check.py`,
`test_check.py` or `examples/`.
