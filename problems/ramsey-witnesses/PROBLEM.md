# Witness graphs for lower bounds on two-colour Ramsey numbers

**State:** draft, not admitted. The owner admits it by merging the batch (`docs/problem-batch.md`).
**Kind:** graph certificate search. **Expected length:** hours per reproduced bound for the
small cases; without end for the larger ones and for any improvement.

## Statement (verbatim)

> QUOTE PENDING. The owner pastes the exact sentences that define the Ramsey number R(s, t) and
> the table of known bounds being worked, from the source below, at admission. Nobody else writes
> this section, and the working agent never edits it.

| Field | Value |
|---|---|
| Source | "Small Ramsey Numbers", Dynamic Survey DS1 of the Electronic Journal of Combinatorics, <https://www.combinatorics.org/ojs/index.php/eljc/article/view/DS1> (revision of 24 April 2026 per the owner's notes); witness graphs for some bounds at <https://users.cecs.anu.edu.au/~bdm/data/ramsey.html> |
| Licence | Survey: **licence to confirm** (the journal's licence for DS1 is not recorded). Data page: **licence to confirm**. Witness graphs from the data page are not copied into this repository until its licence is known; the agent builds its own. |
| Retrieved | pending |

## What the checker decides (our wording, MIT)

R(s, t) is the least N such that every graph on N vertices contains a clique of s vertices or an
independent set of t vertices. A result file gives one graph on `vertices` vertices. `check.py`
searches exhaustively and passes only if the graph has no clique of size s and no independent
set of size t. A pass proves R(s, t) >= vertices + 1.

## Instances and what counts as progress

One file per pair (s, t), s <= t, at `work/results/R-<s>-<t>.txt`, holding the largest witness
found. Progress is a passing file with more vertices than the one on the default branch, or a
first file for a pair. Two kinds of progress are worth keeping:

1. **Reproduced witnesses.** A machine-checkable witness for each published lower bound with
   s, t <= 10 (the owner's research lists this as a gap: witnesses for every lower bound).
2. **Larger witnesses.** Only new if the published bound is current, which a person confirms.

Suggested queue: (3,6) to (3,10), (4,5) to (4,8), (5,5) to (5,7), (6,6). Circulant and Cayley
graphs, Paley-type constructions and local search are the usual tools.

## Reference values (all to confirm)

Recalled and **not confirmed**: R(3,3) = 6, R(3,4) = 9, R(3,5) = 14, R(3,6) = 18, R(3,7) = 23,
R(3,8) = 28, R(3,9) = 36, R(4,4) = 18, R(4,5) = 25, R(5,5) >= 43. The owner copies the survey's
current table for the queue at admission. The working agent is not told any value is open.

## Result file

```
problem: ramsey-witnesses
s: 4
t: 4
vertices: 17

PzlXWmJpZDeJEJbDgp\EJsWk
```

The body is one graph in graph6 format (no `>>graph6<<` header; padding bits zero). ASCII; up to
2048 vertices. The clique search is exhaustive with pruning; a graph with very many large
cliques can take long, and the checker has no time limit of its own.

## Checker

`python -I -B check.py <result-file>`: exit 0 and `PASS ramsey-witnesses s=<s> t=<t> vertices=<n>
bound=R(<s>,<t>)>=<n+1>`; exit 1 and `FAIL ramsey-witnesses <reason>` (lists the clique or the
independent set found); exit 2 and `ERROR ramsey-witnesses <reason>`. Tests: `python -I -B -m
unittest discover -s problems/ramsey-witnesses` (known good, known bad, the 5-cycle as the
standard string `Dhc`, 12 tampered variants, and agreement with brute force on 60 random graphs).

## Working rules

As `docs/problem-batch.md`: write only under `work/`; never edit this file, `check.py`,
`test_check.py` or `examples/`.
