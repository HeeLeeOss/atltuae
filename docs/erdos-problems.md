# Erdős problems for the batch (proposal)

**This is a proposal.** It adds four problems from the Erdős problems collection to the batch of
[`problem-batch.md`](problem-batch.md). Nothing in it is admitted until the owner merges it; until
then no task here is served. Everything below was read on **2026-12-25** and moves weekly: re-check
each value on the day of admission.

## What these problems are, and what a pass would mean

Each problem here asks about a quantity for which one finite, explicit object settles a bound: a
point set, a hypergraph, a tournament or a set of Latin squares. The checker decides whether the
object has the property; it does not decide what the object means for the problem.

| Problem folder | Erdős problem | Kind | Tasks (calibration + open) | A pass on an open instance would mean |
|---|---|---|---|---|
| `erdos-happy-ending` | [#107](https://www.erdosproblems.com/107) | **All or nothing, famous** | 1 + 2 | 33 points with no convex 7-gon (or 65 with no convex 8-gon) would make the Erdős–Szekeres conjecture as stated there false. Anything smaller is no progress |
| `erdos-property-b` | [#901](https://www.erdosproblems.com/901) | Bound improvement | 1 + 3 | A lower upper bound for m(5), m(6) or m(7). The problem (growth in n) is not settled |
| `erdos-schutte-tournaments` | [#902](https://www.erdosproblems.com/902) | Bound improvement | 1 + 1 | A tournament with property S_4 on fewer than 67 vertices. The problem (growth in k) is not settled |
| `erdos-mols` | [#724](https://www.erdosproblems.com/724) | Bound improvement; `MOLS-10` is all or nothing and famous | 1 + 3 | More mutually orthogonal Latin squares of order 10, 12 or 22 than published. The problem (growth in n) is not settled |
| **Total** | | | **4 + 9 = 13** | |

Erdős problem 483 (Schur numbers) was drafted too, but the second wave's `schur-partitions` already
serves S(6), S(7) and S(8), with newer values; a second copy would only compete with it. It was
dropped: its folder is not part of this proposal.

Each folder also ships one example row with no task. **No pass is expected** on any open instance:
every value was reached by specialists, most with large computer searches, and the batch runs pure
Python. A pass on a calibration instance only shows that the method can reproduce a known value.

Even a checked pass is a computer-verified object, not a mathematical result: what it implies, and
whether it is new, is for people to decide ([If a result passes](#if-a-result-passes)).

## Is each problem open?

The site no longer shows whether a problem is open: its blog post "Changes"
(<https://www.erdosproblems.com/forum/thread/blog:9>, 6 October 2026) announced that statuses
such as open or solved would no longer be displayed. Open status was therefore read from two other
places:

- the community database <https://github.com/teorth/erdosproblems>, `data/problems.yaml` (Apache-2.0;
  cited, never copied; latest commit 2026-12-24). It lists 724, 901 and 902 as `open` and 107 as
  `falsifiable`, all last updated 2025-08-31.
- each problem page's own text and "recent developments", and an arXiv search for each quantity.
  Only 107 lists a 2026 development: the page, as read on 2026-12-25, links arXiv 2612.37321, which
  claims an upper bound f(n) <= n^O(1) 2^n. An upper bound of that form does not settle problem 107.

Tao's wiki of AI contributions
(<https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems>) says it is
no longer updated and that its data stops at 30 June 2026. None of the four chosen problems appears
in it.

Each value in each `instances.tsv` gives the page it came from and the date it was read. Sources and
licences are in each `PROBLEM.md`. erdosproblems.com, OEIS (CC BY-SA 4.0), arXiv papers and the
Apache-2.0 database are **cited, never copied**: every statement here is in our own words. The one
CC BY 4.0 source (Aglave et al. 2020) is cited too; nothing is quoted from it.

## The site's terms, AI statement and reporting route (read 2026-12-25)

Everything in this section is our paraphrase, not the site's words; each point gives the page it
comes from. The only text kept as written is the citation format the site asks for.

**Licence and use of the site's text.** No licence for the site's text was found on any page read
(home page, FAQ, forum, links, the problem pages). The blog post "Changes"
(<https://www.erdosproblems.com/forum/thread/blog:9>, 6 October 2026) says the site owner considers
it rude to use the site's text without permission, since it is the work of him and many
contributors. **We take that as the site's term:** its text is cited, never copied or quoted, here
or in any task. Each problem page gives the citation format "T. F. Bloom, Erdős Problem #N,
https://www.erdosproblems.com/N, accessed 2026-12-25", and asks that Erdős's original sources be
cited when referring to a problem.

**From the blog post "Changes"** (same URL and date):

- Its aim is, among other things, to discourage people who simply copy problems into an AI to chase
  a change from open to solved, and to stop the site acting as a store of unexplained AI proofs.
- Comments on problems and proof claims are frozen for now; suggestions for updates may be emailed to
  the site, which the owner applies by hand as he sees fit.
- The site will no longer use credit or ownership language for new results, human or AI.
- Lean formalisations should be registered on Palomar; the site will link verified ones quickly.
  Proofs that are poorly explained and come without a formalisation are unlikely to be added.
- It will link correct formalisations and good write-ups from anyone. Papers must acknowledge their
  sources and say honestly how AI was used; where there is plagiarism or misrepresentation of AI use,
  or AI-generated work is passed off as one's own, the submission will not be posted, even if the
  proof is correct.
- Whoever has a proof, AI-made or not, should write it up carefully themselves rather than have an AI
  produce the document; someone who cannot understand their proof should get help writing it up.
- The owner's closing advice: use AI as you like, but keep mathematics a human activity.

**From the FAQ** (<https://www.erdosproblems.com/faq>):

- Status updates may be sent by comment or by email; with comments frozen, email is the route left.
- Do not trust that a problem listed as unsolved is unsolved: do your own literature search before
  putting in much effort.
- Erdős prizes are paid by a foundation, not the site, and only after a solution is published in a
  reputable journal with evidence that Erdős offered the amount.

**From the forum page** (<https://www.erdosproblems.com/forum>): its rules forbid spam, harassment and
other unpleasantness, and some comments are moderated.

## Rules every task here adds

`make_tasks.py` adds these, and one acceptance criterion, to each of the 13 tasks; the other tasks of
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
3. **A person writes it up and publishes it elsewhere first**: a careful write-up by someone who
   understands the result, published in a stable public place such as arXiv. It cites its sources,
   Erdős's included, and says honestly how AI was used. Ideally it comes with a Lean formalisation
   registered on Palomar, as the site asks. It is written by a person, not generated, and claims no
   credit or priority.
4. **Only then** may the owner decide whether to tell the site, by the route it names at that time
   (today, email; comments and proof claims are frozen). Before then, nothing is posted, emailed or
   submitted anywhere.

**Problem 107 is a special case.** The only outcome possible here is a disproof: a point set showing
f(k) > 2^(k-2) + 1. The page says Erdős offered $500 for a proof but only $100 for a disproof, and
that Graham offered $1000 for a proof. Any prize is for its payers to decide, after journal
publication; nothing here claims or asks for one.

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
| #483 (Schur numbers) | Drafted, then dropped: the second wave's `schur-partitions` serves the same values, with newer records |

## What is not confirmed

- **Open status** rests on the database's state of 2025-08-31 and on searches of 2026-12-25; the site
  itself no longer shows it. A value could have been beaten in a paper this search missed.
- `B-6`, `B-7` (147, 421, Aglave et al. 2020): no later improvement was found, but neither is
  stated as best known by a 2026 source read here. The number of vertices of the 421-edge
  construction for m(7) was not established from the paper: the 31-vertex file rebuilt here is one
  construction of that size, and a smaller hypergraph on more than 64 vertices
  (`MAX_VERTICES`) would be refused, so the limit may exclude a real improvement on `B-7`.
- `MOLS-22` (4) rests on one unrefereed preprint (Rosin, arXiv 2611.16299, December 2026), whose
  constructions this branch has not rechecked.
- `MOLS-12` (5): from OEIS A001438 and from its absence among the orders Rosin (arXiv 2611.16299,
  December 2026) improves; no other compilation was read.
- `T-4` (67): the smallest known S_4 tournament per OEIS A362137 and Jeffries (arXiv 2604.08790);
  whether a non-Paley tournament on fewer vertices has been reported elsewhere was not established.
  The lower bound 31 in the record is the page's general bound 2^(k+1) - 1; a better lower bound for
  f(4) is reported (a review cites Graham and Spencer, 1971, as giving f(4) > 47), but no source
  stating it was opened here, so it is not used.
- `ES-6` (17): the Szekeres–Peters computation of 2006, as the body of Heule and Scheucher (arXiv
  2403.00737) reports it; the 2006 paper itself was not read.
- The "last edited 24 December 2026" date of page 107 is what the live page said on 2026-12-25; an
  archived copy of 2026-12-12 shows an earlier edit date, so the edit falls between those days.
- Whether the site's text carries any licence: none found, and the site asks that its text not be
  used without permission, so it is cited only.
- The time limits were measured on one machine; the sandbox may be slower.

## Acceptance

| AC | Case | Required evidence |
|---|---|---|
| AC-E01 | Each checker passes its good example with the exact line, fails its bad example, refuses tampered and hostile files, and agrees with a naive method | `python -I -B problems/<folder>/test_check.py` for the four folders (17 tests each) |
| AC-E01a | A file that beats a value recorded as `exact` is an `ERROR`, never a pass | `test_beating_a_value_recorded_as_exact_is_an_error` in each suite |
| AC-E02 | Each checker's search is exhaustive where it decides non-existence (convex k-gon, two-colouring, undominated k-set) | The `agree` test in each suite, and a review of `check.py` by a person |
| AC-E03 | The existing task files of both waves are unchanged | `git diff --stat origin/main -- tasks/` shows only the 13 new files; `python -I -B problems/make_tasks.py --check` |
| AC-E04 | Every task here carries the no-claim and no-contact rules | `tasks/atltuae-batch-erdos*.json`: the objective text and the last acceptance criterion |
| AC-E05 | Every value has a source and a date read | Each `instances.tsv`; `python -I -B problems/test_batch.py` |
| AC-E06 | The site's terms and AI statement are recorded in paraphrase, with URL and date | This document; **not confirmed** by the owner |
| AC-E07 | A pass is handled as [If a result passes](#if-a-result-passes) says | **Not shown**: no open instance has passed |
| AC-E08 | Each source's licence permits the use made of it | **Not met by this draft**: the owner confirms that citing the site, OEIS, arXiv and the database is enough |
| AC-E09 | A search that runs out of its node budget (Property B) ends as `ERROR`, never `PASS` | `erdos-property-b/check.py` (`MAX_NODES`) and its hostile cases |
