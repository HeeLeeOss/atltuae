# Problem batch: further candidates

> Status: **draft**, 2026-12-24, beside [`problem-batch.md`](problem-batch.md). A candidate is
> not admitted. Each needs, before admission, what the six admitted problems have: a statement
> in our own words with a short quotation only where the source's licence allows it, the source,
> its licence as read and the retrieval date; values with their status (exact, reported, best
> known) and source in an `instances.tsv`; a checker with tests in the format of
> `problem-batch.md`; and a person's check that it is not already done.

The rows below were written offline and not fetched. Every "known", "best known", "open" or
numeric value is **recalled and to confirm**. The source review of 2026-12-24, done for the six
admitted problems, showed that such recall goes stale fast in this area: values on Wikipedia lag
behind, some named tables have moved or closed, and several "open" cells have been settled. The
corrections it found that touch rows here are in the last section. Sources are the public pages the problem is usually
stated on; several come from the owner's research lists, which are not quoted. None is in the
excluded fields (health, climate and environment, civic and law, language and culture).

**Length**: *hours* (a few runs reach the known values), *days* (reaching the known values is
itself long), *open-ended* (any amount of search can be spent; improvement is uncertain).
**Licence**: *BY-SA* = Wikipedia text, CC BY-SA 4.0, which is not on the MIT input list, so a
quotation needs the owner's decision or another source; *to confirm* = not recorded anywhere the
drafter could read; *PD?* = possibly public domain (a US government work), to confirm.
**Fit**: *good*, *fair*, or *weak* with the reason. Weak rows are kept so they are not proposed
again without the reason being addressed.

**Rows C03, C07, C08, C12, C13, C18 and O07 are proposed as the second wave** (2026-12-25): see
[Second wave, proposed](problem-batch.md#second-wave-proposed). Their values and sources there
replace what the rows below say.

## Extensions of the six exemplars (new units, same checker)

| ID | Statement | Source | Why a Python checker decides it | Length | Licence | Fit |
|---|---|---|---|---|---|---|
| X01 | Van der Waerden lower bounds for three or more colours, k = 4 to 6 | Wikipedia, van der Waerden number | Existing `vdw-lower-bounds` checker, colours up to 10 | open-ended | BY-SA | good |
| X02 | Off-diagonal van der Waerden numbers W(k1, k2) lower bounds | Wikipedia, van der Waerden number | Needs a variant checker with one length per colour; same mask method | open-ended | BY-SA | good |
| X03 | Sorting networks: smallest size with depth fixed at the best known, 18 to 24 channels (depth is settled up to 17) | Best-known list (sorting networks) | Existing checker reports both measures | open-ended | to confirm | good |
| X04 | Mixed-level covering arrays (different alphabet per column) | Covering Array Repository, covering-arrays.org (no licence stated: cite, do not copy) | Variant of `covering-arrays`; same exhaustive column check | open-ended | to confirm | good |
| X05 | Orthogonal arrays of strength 2 and 3 (index 1) for small parameters | Wikipedia, orthogonal array | Variant checker: every tuple exactly once | days | BY-SA | fair: many cases settled |
| X06 | Matrix multiplication schemes with integer coefficients only, formats up to 5x5x5 (Z is already a field of `matmul-rank`; this row would add the formats it lacks) | A maintained list of ranks (MIT); the Lille catalogue is being rebuilt and states no licence | Existing `matmul-rank` checker | open-ended | to confirm | good |
| X07 | Multicolour Ramsey: R(3,3,3,3) lower bound witness (a 4-colouring of a complete graph with no monochromatic triangle) | Small Ramsey Numbers survey (no licence stated: cite, do not copy) | Variant checker: O(n^3) triangle test per colour | open-ended | to confirm | good |
| X08 | Ramsey witnesses for R(C4, Kn) and other graph-versus-graph numbers | Small Ramsey Numbers survey (no licence stated: cite, do not copy) | Variant checker: forbidden-subgraph search, exhaustive for small graphs | days | to confirm | fair |
| X09 | Upper bounds for related autocorrelation constants (the step-function bounds in the same family as minimum overlap) | Papers listing these constants (arXiv) | Same exact step-function method as `min-overlap`, different functional | days | to confirm | weak, as for `min-overlap`: these constants are improved by GPU searches with huge witnesses, so a record is not expected; calibration only |

## Combinatorial certificates

| ID | Statement | Source | Why a Python checker decides it | Length | Licence | Fit |
|---|---|---|---|---|---|---|
| C01 | Golomb rulers with m marks shorter than the best known, m = 29 to 40 | Wikipedia, Golomb ruler | All pairwise differences distinct: O(m^2), exact | open-ended | BY-SA | fair: best known come from algebraic constructions, improvement unlikely |
| C02 | A Costas array of order 32 or 33 (none known, to confirm) | Wikipedia, Costas array | Permutation with distinct displacement vectors: O(n^2) | open-ended | BY-SA | weak: all or nothing, no partial progress |
| C03 | Covering designs C(v, k, t) with fewer blocks than the table | La Jolla Covering Repository | Every t-subset lies in a block: enumerate C(v, t) subsets | open-ended | to confirm | good |
| C04 | Constant-weight binary codes A(n, d, w): larger codes than the table | Tables of constant-weight codes | Pairwise Hamming distance and weights: O(N^2 n) | open-ended | to confirm | good |
| C05 | Binary codes A(n, d), n <= 28: larger codes than the table | Tables of binary code bounds | Pairwise distance; big-integer XOR and popcount | open-ended | to confirm | fair: many entries are long settled |
| C06 | Best known linear codes over GF(2), GF(3), GF(4): a code with larger minimum distance | Code tables (best known linear codes) | Minimum distance by enumerating all q^k codewords, k up to about 24 | open-ended | to confirm | fair: checker limited to small dimension |
| C07 | Schur number S(6): a partition of 1..n into 6 sum-free sets, larger n | Wikipedia, Schur number | No x + y = z within a part: O(n^2) | open-ended | BY-SA | good |
| C08 | Weak Schur numbers WS(k), k = 5, 6: larger partitions | Wikipedia, Schur number | As C07 with x != y | open-ended | BY-SA | good |
| C09 | Cap sets in F_3^n, n = 7, 8: larger caps | Wikipedia, cap set | No three distinct points summing to zero: O(N^2) with a set | open-ended | BY-SA | fair: values for small n may be settled |
| C10 | Sidon sets: largest subsets of 1..n with distinct pairwise sums | Wikipedia, Sidon sequence | Distinct sums: O(m^2) | days | BY-SA | weak: largely settled for small n |
| C11 | Zarankiewicz numbers z(m, n; 2, 2): 0-1 matrices with more ones and no 2x2 all-ones submatrix | Wikipedia, Zarankiewicz problem | Pairwise row intersections at most 1 | days | BY-SA | fair |
| C12 | Snake-in-the-box: longer induced paths in the hypercube, dimension 9 to 13 | Wikipedia, snake-in-the-box | Path is induced: adjacency by one-bit difference, O(L^2) | open-ended | BY-SA | good |
| C13 | Coil-in-the-box: longer induced cycles, dimension 9 to 13 | Wikipedia, snake-in-the-box | As C12 for a cycle | open-ended | BY-SA | good |
| C14 | Shorter superpermutations for n = 7 (a string containing every permutation of 7 symbols) | Wikipedia, superpermutation | Every permutation appears as a substring: slide a window, O(L) | open-ended | BY-SA | fair: lower bound far below, improvement uncertain |
| C15 | Hadamard matrix of order 668 (smallest order unknown, to confirm) | Wikipedia, Hadamard matrix | H H^T = n I with rows as bit strings: O(n^2) popcounts | open-ended | BY-SA | weak: all or nothing |
| C16 | Three mutually orthogonal Latin squares of order 10 | Wikipedia, Graeco-Latin square | Orthogonality by pair sets: O(n^2) | open-ended | BY-SA | weak: all or nothing, believed very hard |
| C17 | Cages: a cubic graph of girth 13 with fewer vertices than the best known | Wikipedia, cage (graph theory) | Regularity, then girth by BFS from each vertex | open-ended | BY-SA | good |
| C18 | Degree-diameter problem: larger graphs for given degree and diameter | Table of the degree-diameter problem (combinatoricswiki) | Degrees, then diameter by BFS from each vertex | open-ended | to confirm | good |
| C19 | Rectilinear crossing number of K_n, n = 28 to 100: point sets with fewer crossings | Rectilinear crossing number project pages | Count convex quadrilaterals of integer points exactly: O(n^4), or O(n^2 log n) by angular sort | open-ended | to confirm | good |
| C20 | Heilbronn triangle problem: n points in the unit square with larger minimum triangle area | Wikipedia, Heilbronn triangle problem | Rational coordinates; every triangle's area exactly: O(n^3) | open-ended | BY-SA | good |
| C21 | No-three-in-line: 2n points on an n x n grid, larger n than verified | Wikipedia, no-three-in-line problem | Integer collinearity test for every triple, or by slopes | open-ended | BY-SA | fair: existence for small n is long known |
| C22 | Turán-type: graphs on n vertices with no 4-cycle and more edges than tabled | Tables of ex(n, C4) | No two vertices share two neighbours | days | to confirm | fair |
| C23 | Kissing configurations with integer coordinates in dimensions 9 to 16 | Kissing number tables | Equal norms and pairwise inner products at most half the norm, all integers | open-ended | to confirm | fair: records may need irrational coordinates |
| C24 | Circle packings in a square with rational centres, certified near the best known radius | Packomania | Exact rational distance and boundary checks | open-ended | to confirm | weak: the site is not taking submissions in January (owner's notes), and a rational certificate only nears an irrational record |
| C25 | Steiner systems and 2-designs with small open parameters | Handbook tables of designs | Every pair (or t-set) in exactly lambda blocks | open-ended | to confirm | weak: all or nothing |
| C26 | Difference triangle sets and Golomb-ruler families with smaller span | Wikipedia, Golomb ruler (related) | Distinct differences across rulers | open-ended | BY-SA | fair |
| C27 | Graceful labellings for trees of a given class beyond verified sizes | Wikipedia, graceful labeling | Labelling checks O(n); completeness of the tree class needs a tree generator in the checker | days | BY-SA | weak: the "all trees up to n" claim is already verified far, to confirm |
| C28 | Erdős discrepancy-type sequences for discrepancy 3 | Wikipedia, Erdős discrepancy problem | Every homogeneous progression's partial sums bounded: O(n log n) | open-ended | BY-SA | weak: the problem is solved; only bounds for a constant remain |
| C29 | Larger sum-free subsets or sets with few sums (sums and differences constants, via explicit finite sets) | arXiv papers on the sums-and-differences constant | Exact sizes of A+A and A-A: O(n^2) | days | to confirm | good, if the source's formula is quoted exactly |
| C30 | Union-free and cover-free families with more sets than tabled | Tables in combinatorics papers | Exhaustive union checks over pairs | days | to confirm | fair |

## Number theory and computation

| ID | Statement | Source | Why a Python checker decides it | Length | Licence | Fit |
|---|---|---|---|---|---|---|
| N01 | Busy Beaver holdouts: non-halting certificates for 6-state or 2-symbol machines (cyclers, translated cyclers, finite-automaton certificates) | bbchallenge.org | A simulator plus a certificate checker per technique; exact | open-ended | to confirm (proofs repository CC BY 4.0 per the owner's notes) | good, but the checker is the largest piece of work; sending results upstream is a guest step |
| N02 | Primality certificates (Pratt or Pocklington) for primes listed in a public factor table | Cunningham Project tables | Verify each certificate exactly: modular exponentiation and recursion | open-ended | to confirm | fair: the table's data must be copied into the repository and its licence allows that only if confirmed |
| N03 | Erdős–Straus: certificates 4/n = 1/x + 1/y + 1/z for every n in a range | Wikipedia, Erdős–Straus conjecture | Fraction check per n; a range is closed when every n has a file entry | open-ended | BY-SA | weak: verified far beyond what this machine can extend, to confirm |
| N04 | Goldbach: certificates p + q = n for every even n in a range | Wikipedia, Goldbach's conjecture | Deterministic Miller–Rabin for 64-bit inputs | open-ended | BY-SA | weak: verified to about 4 x 10^18 elsewhere, to confirm |
| N05 | Collatz: stopping-time and path records with certificates | Wikipedia, Collatz conjecture | Replay each trajectory exactly | days | BY-SA | weak: completeness of a range is not certificate-checkable; existing searches are far ahead |
| N06 | Prime gaps: first occurrences of maximal or record gaps with primality certificates | Prime gap list project | Certify both ends prime and every number between composite (a factor each) | open-ended | to confirm | weak: "first occurrence" needs exhaustive search that a certificate cannot show |
| N07 | Shortest addition chains for n in a range matching the conjectured length | Wikipedia, addition chain | Chain validity is exact; minimality is not certified | days | BY-SA | weak: only upper bounds are checkable |
| N08 | Egyptian fraction representations with fewer or smaller terms for listed fractions | Wikipedia, Egyptian fraction | Exact fraction sum | days | BY-SA | weak: no published target list confirmed |
| N09 | Integer relations and identities for constants (PSLQ outputs) proved by exact recomputation | Papers with conjectured identities | Exact rational checks only for algebraic cases | days | to confirm | weak: most identities need real-number proof |
| N10 | Recompute a public-domain table of the US National Bureau of Standards handbook of mathematical functions in exact or high precision | NBS Applied Mathematics Series 55 (public domain, to confirm) | Python `decimal` with a stated precision and error bound; entries compared digit by digit | days | PD? | fair: a rigorous error bound needs interval reasoning, not only `decimal` |
| N11 | Recompute the isentropic and normal-shock tables of NACA Report 1135 | NASA Technical Reports Server (public domain per the owner's notes, to confirm) | Closed-form formulas evaluated exactly in rationals where possible, then rounded as the table rounds | days | PD? | fair: the "moves" rule may call for a named expert; owner decides |
| N12 | Number-theoretic tables in public-domain government reports (for example, tables of primitive roots or class numbers) | NBS and NASA reports, to confirm | Each entry recomputed by a second method in the checker | days | PD? | fair: the checker does the work, so "independent" needs a second method |
| N13 | Sequences with the keyword "more" in the OEIS: new terms, kept here only | OEIS | Each term recomputed by a second method in the checker | days | BY-SA (OEIS is CC BY-SA 4.0, to confirm) | weak: the OEIS forbids AI-generated submissions (owner's notes), so nothing may be sent; the check is a recomputation, not a certificate |
| N14 | Large Fermat-type numbers: new factors | FermatSearch | Division by the factor, exact | open-ended | to confirm | weak: this is volunteer computing where a plain client does better than an agent |
| N15 | Factor composites on the Cunningham wanted lists | Cunningham Project | Division, exact | open-ended | to confirm | weak: needs GNFS-class software; pure Python will not reach the list |

## Optimisation with exact objective checks

| ID | Statement | Source | Why a Python checker decides it | Length | Licence | Fit |
|---|---|---|---|---|---|---|
| O01 | Capacitated vehicle routing: better solutions for benchmark instances | CVRPLIB | Recompute route loads and the rounded distance sum exactly as the benchmark specifies | open-ended | to confirm (instance data must be copied in) | fair: improvements on small instances are long settled |
| O02 | Quadratic assignment: better permutations for QAPLIB instances | QAPLIB | Objective recomputed exactly from the instance matrices | open-ended | to confirm | weak: the page is stale (owner's notes) and the small instances are solved |
| O03 | Traveling salesman: shorter tours for public TSPLIB instances | TSPLIB | Tour is a permutation; length with the instance's rounding rule | open-ended | to confirm | weak: TSPLIB optima are known; only very large instances are open, beyond Python |
| O04 | Max-clique and graph colouring benchmark instances (DIMACS): better solutions | DIMACS challenge instances | Clique or colouring validity, exact | open-ended | to confirm | weak: mostly settled |
| O05 | Job-shop scheduling benchmark instances: better makespans | Public job-shop benchmark sets | Recompute the schedule's feasibility and makespan | open-ended | to confirm | fair |
| O06 | Bin-packing and cutting-stock instances with gaps: better packings | Public OR-Library sets | Feasibility and count, exact | days | to confirm | weak: OR-Library licence unclear |
| O07 | Low-autocorrelation binary sequences: higher merit factor for lengths 300 to 1000 | Published tables (arXiv) | Exact integer autocorrelations: O(n^2) | open-ended | to confirm | good |
| O08 | Binary sequences with low peak sidelobe level for lengths 106 and above | Published tables (arXiv) | Exact aperiodic autocorrelations: O(n^2) | open-ended | to confirm | good |
| O09 | Golay complementary pairs and related sequence pairs of untried lengths | Wikipedia, complementary sequences | Sum of autocorrelations zero, exact | open-ended | BY-SA | weak: all or nothing for given lengths |
| O10 | Optimal-ish binary codes for DNA-storage-style constraints (weight, run length) | Papers with tables (arXiv) | Constraint and distance checks, exact | days | to confirm | fair |
| O11 | Small circuits: fewer gates for fixed Boolean functions (for example, small multipliers or S-boxes) | Published circuit-size tables | Evaluate the circuit on all 2^n inputs, exact | open-ended | to confirm | good for n up to about 20 |
| O12 | Shorter straight-line programs for fixed linear maps over GF(2) | Published SLP benchmarks | Evaluate on a basis; compare matrices exactly | open-ended | to confirm | good |

## Graph and geometry certificates

| ID | Statement | Source | Why a Python checker decides it | Length | Licence | Fit |
|---|---|---|---|---|---|---|
| G01 | Unit-distance graphs with chromatic number 5 and fewer vertices | Wikipedia, Hadwiger–Nelson problem | Unit distances need exact algebraic coordinates, and 5-chromaticity needs a SAT proof check | open-ended | BY-SA | weak: neither part fits a standard-library checker |
| G02 | Point sets with no empty convex hexagon, more points | Wikipedia, happy ending problem (related) | Exact orientation tests over all 6-subsets: O(n^6) | days | BY-SA | weak: settled for empty hexagons (to confirm) |
| G03 | Point sets with no convex 7-gon, larger than known | Wikipedia, happy ending problem | O(n^7) exact test | open-ended | BY-SA | weak: checker too slow beyond about 35 points |
| G04 | Graphs with large girth and chromatic number for small orders | Tables in graph theory papers | Girth by BFS, chromatic number needs exhaustive colouring search in the checker | days | to confirm | weak: the lower-bound half is not certificate-checkable |
| G05 | Strongly regular graphs with open parameters | Table of strongly regular graphs (public website) | Regularity and the two common-neighbour counts, exact | open-ended | to confirm | weak: all or nothing |
| G06 | Planar graph drawings with fewer crossings for specific complete bipartite graphs | Wikipedia, Zarankiewicz crossing number conjecture | A drawing's crossing count needs a planarization checker | open-ended | BY-SA | weak: the checker is large |
| G07 | Equiangular lines in dimensions 18 to 40: more lines than the table | Wikipedia, equiangular lines | Gram matrix with integer entries; rank and positive semidefiniteness exactly | open-ended | BY-SA | fair: PSD check in exact arithmetic is doable (LDL with fractions) |
| G08 | Spherical designs with fewer points | Tables of spherical designs | Needs exact algebraic coordinates | open-ended | to confirm | weak |
| G09 | Polyomino packings and tilings records (packing center categories with integer geometry) | The Packing Center (packing records) | Integer-cell placement checked exactly | open-ended | to confirm | fair: only the integer-grid categories fit |
| G10 | Orchard-planting problem: more 3-point lines for n points | Wikipedia, orchard-planting problem | Exact collinearity of rational points | days | BY-SA | fair: values for small n settled |

## What the source review corrected (2026-12-24)

These apply to the rows above as well as to the six problems; see each problem's `PROBLEM.md`.

- **Covering arrays:** the Arizona State University tables are now behind a login; their successor
  is the Covering Array Repository (covering-arrays.org), which states no licence. NIST's tables
  are not best known and are not a target.
- **Sorting networks:** sizes up to 12 and depths up to 17 are settled; sizes 13 and 16 are
  reported settled in a 2026 preprint.
- **Matrix multiplication:** the best value depends on the field (4x4x4 is 48 over Q, 49 with
  integer coefficients, 47 over GF(2)); many 2 x m x p formats are settled or reported settled.
- **Ramsey numbers:** program-checked witnesses at the current lower bound already exist for every
  small pair, so "witnesses are missing" is not a reason to admit a Ramsey row.
- **Van der Waerden numbers:** Wikipedia is behind several December 2026 values; the newest
  table is the MIT-licensed Leaps in Bounds.
- **Minimum overlap and related constants:** improved weekly in the ninth decimal and beyond; a
  calibration problem here, not a record problem.

## Count of rows

Extensions 9, combinatorial 30, number theory 15, optimisation 12, graphs and geometry 10:
**76 candidates**. Of these, 31 are marked weak, for the reason given in their row.
