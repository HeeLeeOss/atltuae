# Erdős problems for the batch (proposal)

**This is a proposal.** It adds five problems from the Erdős problems collection to the batch of
[`problem-batch.md`](problem-batch.md). Nothing in it is admitted until the owner merges it; until
then no task here is served. Everything below was read on **2026-12-25** and moves weekly: re-check
each value on the day of admission.

## What these problems are, and what a pass would mean

Each problem here asks about a quantity for which one finite, explicit object settles a bound: a
point set, a colouring, a hypergraph, a tournament or a set of Latin squares. The checker decides
whether the object has the property; it does not decide what the object means for the problem.

| Problem folder | Erdős problem | Kind | Tasks (calibration + open) | A pass on an open instance would mean |
|---|---|---|---|---|
| `erdos-happy-ending` | [#107](https://www.erdosproblems.com/107) | **All or nothing, famous** | 1 + 2 | 33 points with no convex 7-gon (or 65 with no convex 8-gon) would make the Erdős–Szekeres conjecture as stated there false. Anything smaller is no progress |
| `erdos-schur-numbers` | [#483](https://www.erdosproblems.com/483) | Bound improvement | 1 + 3 | A higher lower bound for S(6), S(7) or S(8). The problem (growth in k) is not settled |
| `erdos-property-b` | [#901](https://www.erdosproblems.com/901) | Bound improvement | 1 + 3 | A lower upper bound for m(5), m(6) or m(7). The problem (growth in n) is not settled |
| `erdos-schutte-tournaments` | [#902](https://www.erdosproblems.com/902) | Bound improvement | 1 + 1 | A tournament with property S_4 on fewer than 67 vertices. The problem (growth in k) is not settled |
| `erdos-mols` | [#724](https://www.erdosproblems.com/724) | Bound improvement; `MOLS-10` is all or nothing and famous | 1 + 3 | More mutually orthogonal Latin squares of order 10, 12 or 22 than published. The problem (growth in n) is not settled |
| **Total** | | | **5 + 12 = 17** | |

Each folder also ships one example row with no task. **No pass is expected** on any open instance:
every value was reached by specialists, most with large computer searches, and the batch runs pure
Python. A pass on a calibration instance only shows that the method can reproduce a known value.

Even a checked pass is a computer-verified object, not a mathematical result: what it implies, and
whether it is new, is for people to decide ([If a result passes](#if-a-result-passes)).

## Is each problem open?

The site no longer shows whether a problem is open. Its blog post "Changes"
(<https://www.erdosproblems.com/forum/thread/blog:9>, 6 October 2026) says: "No problem statuses:
The site will not display the statuses of any problems (e.g. open, solved, etc.)." Open status was
therefore read from two other places:

- the community database <https://github.com/teorth/erdosproblems>, `data/problems.yaml` (Apache-2.0;
  cited, never copied; latest commit 2026-12-24). It lists 483, 724, 901 and 902 as `open` and 107 as
  `falsifiable`, all last updated 2025-08-31.
- each problem page's own text and "recent developments", and an arXiv search for each quantity.
  Only 107 lists a 2026 development, an upper bound f(n) <= n^O(1) 2^n, which does not settle it.

Tao's wiki of AI contributions
(<https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems>) says "The
wiki is no longer updated. The latest data is as of Jun 30, 2026." None of the five chosen problems
appears in it.

Each value in each `instances.tsv` gives the page it came from and the date it was read. Sources and
licences are in each `PROBLEM.md`. erdosproblems.com, OEIS (CC BY-SA 4.0), arXiv papers and the
Apache-2.0 database are **cited, never copied**: every statement here is in our own words. The one
CC BY 4.0 source (Aglave et al. 2020) is cited too; nothing is quoted from it.

## The site's terms, AI statement and reporting route (read 2026-12-25)

No licence for the site's own text was found on any page read (home page, FAQ, forum, links, the
problem pages). Each page asks to be cited as: "When referring to this problem, please use the
original sources of Erdős. If you wish to acknowledge this website, the recommended citation format
is: T. F. Bloom, Erdős Problem #N, https://www.erdosproblems.com/N, accessed 2026-12-25".

From the blog post "Changes" (<https://www.erdosproblems.com/forum/thread/blog:9>, 6 October 2026):

- "A hiatus on problem comments and proof claims: I will freeze new problem comments and proof
  claims. General threads and blog posts will remain open to comments. Problem comments and proof
  claims may be reinstated in the future. Until then, suggestions for updates can be emailed to
  [the site's address], and I will update the site manually as I see appropriate."
- "No credit/ownership language to describe future solutions: The site will continue to record
  relevant results and theorems, but will no longer use credit-giving language for a result (human
  or AI)."
- "Papers should acknowledge their sources and honestly disclose how AI was use; where there is
  evidence of plagiarism or misrepresentation about AI use, I may decline to feature the submission,
  even if the proof is correct."
- "If you have a proof (AI-created or otherwise) then you should take time to carefully write up
  the proof yourself (rather than asking an AI to generate a PDF for you)."
- "Use AI as you like -- but do not abandon mathematics as a human activity."

From the FAQ (<https://www.erdosproblems.com/faq>):

- "If you have an update on the status of any problem, please leave a comment below the problem or
  email me" (the comment route is frozen by the post above, so email is the route left).
- "Do not assume that an 'unsolved' problem is in fact unsolved, and do your own literature search
  before investing significant effort into finding a solution."
- Prizes: "Prizes will only be awarded after the publication of a solution in a reputable journal,
  with accompanying documentation verifying that Erdős offered that amount." Of the five problems
  only 107 carries a prize in the database ($500).

From the forum page (<https://www.erdosproblems.com/forum>): "The rules are basic common sense:
obvious spam and harassment will not be allowed, nor any other kind of unpleasantness."

## Rules every task here adds

`make_tasks.py` adds these, and one acceptance criterion, to each of the 17 tasks; the other tasks of
the batch are unchanged byte for byte.

- Claim nothing beyond the line the checker printed. No file may say that an Erdős problem, a
  conjecture or a bound is solved, settled, disproved, improved or new, even after `IMPROVES`.
- Contact no one: post, comment, email, open an issue or submit nothing to erdosproblems.com, its
  forum, any database, wiki, author or journal.

All the rules of `problem-batch.md` still hold (work only in the instance's folder, no network, never
edit a checker or a record).

## If a result passes

Nothing leaves this repository until every step below is done, in order, by people:

1. **A person reruns the checker on a clean machine**: a fresh clone of the default branch, then
   `python -I -B problems/verify_all.py` on the pull request, exactly as `problem-batch.md` describes.
   The agent's own run does not count.
2. **A second person checks the mathematics**: that the object has the property by an independent
   method (not this checker), that the value in `instances.tsv` was still the best published one
   that day (a fresh literature search, as the site's FAQ asks), and what the object does and does
   not imply for the Erdős problem.
3. **The site's rules and AI policy are followed**: any report goes by the route the site names at
   that time (today, email to the site; comments and proof claims are frozen), is written up by a
   person who understands it, cites its sources and says plainly how AI was used. No credit or
   priority is claimed.
4. **Only then** may the owner decide whether to send anything, and to whom. Before then, nothing is
   posted, emailed or submitted anywhere.

## Problems considered and not chosen

| Problem | Why not |
|---|---|
| #86 (C4-free subgraphs of the cube) | The small cases do not bear on the asymptotic question; ex(Q8, C4) = 682 is now settled (arXiv 2611.27284) and Q9 has no published value |
| #500 (Turán density of K4^3) | No source found for exact small values to calibrate against; the density question is not settled by one finite object |
| #183 | Solved |
| #64 (Erdős–Gyárfás) | Checking for cycles of every power-of-two length is costly, and no verified range was found |
| #19, #23, #128, #149, #167, #583, #628, #743 | A counterexample needs a proof that something does not exist; no small certificate shows it |
| #551, #556, #617, #993, #1160 | Proof claims exist |
| #723 (projective plane of order 12) | Far beyond reach |
| #242, #287, #375, #398, #779 | Already verified far beyond what pure Python can reach |
| #1020 | The current frontier could not be established |
| #106, #507 | Wording or exactness of the published values unclear |
| #36 (minimum overlap) | Already in the batch as `min-overlap` |

## What is not confirmed

- **Open status** rests on the database's state of 2025-08-31 and on searches of 2026-12-25; the site
  itself no longer shows it. A value could have been beaten in a paper this search missed.
- `S-7` (1696, Rowley 2021) and `B-6`, `B-7` (147, 421, Aglave et al. 2020): no later improvement
  was found, but none of these is stated as best known by a 2026 source read here.
- `MOLS-12` (5): from OEIS A001438 and from its absence among the orders Rosin (arXiv 2611.16299,
  December 2026) improves; no other compilation was read.
- `T-4` (67): the smallest known S_4 tournament per OEIS A362137 and Jeffries (arXiv 2604.08790);
  whether a non-Paley tournament on fewer vertices has been reported elsewhere was not established.
- `ES-6` (17): the Szekeres–Peters computation, as cited by Heule and Scheucher; the 2006 paper itself
  was not read.
- Whether the site's text carries any licence: none found, so it is cited only.
- The time limits were measured on one machine; the sandbox may be slower.

## Acceptance

| AC | Case | Required evidence |
|---|---|---|
| AC-E01 | Each checker passes its good example with the exact line, fails its bad example, refuses tampered and hostile files, and agrees with a naive method | `python -I -B problems/<folder>/test_check.py` for the five folders (16 tests each) |
| AC-E02 | Each checker's search is exhaustive where it decides non-existence (convex k-gon, two-colouring, undominated k-set) | The `agree` test in each suite, and a review of `check.py` by a person |
| AC-E03 | The existing 145 task files are unchanged | `git diff --stat -- tasks/` shows only the 17 new files; `python -I -B problems/make_tasks.py --check` |
| AC-E04 | Every task here carries the no-claim and no-contact rules | `tasks/atltuae-batch-erdos*.json`: the objective text and the last acceptance criterion |
| AC-E05 | Every value has a source and a date read | Each `instances.tsv`; `python -I -B problems/test_batch.py` |
| AC-E06 | The site's terms and AI statement are recorded as quoted | This document; **not confirmed** by the owner |
| AC-E07 | A pass is handled as [If a result passes](#if-a-result-passes) says | **Not shown**: no open instance has passed |
| AC-E08 | Each source's licence permits the use made of it | **Not met by this draft**: the owner confirms that citing the site, OEIS, arXiv and the database is enough |
