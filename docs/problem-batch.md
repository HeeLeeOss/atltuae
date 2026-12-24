# Problem batch: independent problems for unattended work

> Status: **draft for the owner's approval**, 2026-12-24. Nothing here is in force until the owner
> merges it. Merging the batch is the owner's admission of every problem in it.

The owner is away from 2026-12-28 and wants this repository's problems worked while nobody can
merge. This document defines a **batch**: a set of independent problems, admitted together by
a person before leaving, each worked by an unattended agent in the platform's sandbox, each
result left as its own pull request that nobody merges until a person is back and has re-run the
checker. It also proposes the plan amendment that allows this before milestone H0 exists.

Six exemplar problems are under `problems/`, with task files in `tasks/atltuae-batch-*.json`.
Further candidates are in [`problem-batch-candidates.md`](problem-batch-candidates.md).

## What makes a problem fit a batch

Every rule below follows from how the platform serves and runs tasks today.

| Rule | Why |
|---|---|
| The task has no `after`, or only tasks already done | A task waiting on an undone task is not served, and nothing merges while the owner is away |
| The task writes only inside `problems/<id>/work/` | Batch problems must never touch each other's files, so any order of runs and any set of unmerged pull requests is safe |
| `riskTier` is `low` or `medium`; there is no `performedBy: person` | A `high` task, or a person's task, is never built unattended |
| The statement, any data and the checker are in the repository | The sandbox has no network |
| The checker is plain Python 3, standard library only | The sandbox has Python 3 and git, and no Node, npm or pnpm. No package installs are assumed |
| Partial progress is itself checkable | A run can be cut off at any time (usage limit, time); whatever it committed must still be judged |
| The work is long | Recent tasks took 2 to 14 minutes and a run works one task of a project at a time; a batch of short tasks is used up in a day |
| Proof-assistant output is advisory only | No axiom audit exists here yet, so a Lean or Rocq result cannot decide a verdict |

The six exemplars were chosen to differ in kind: a colouring certificate (van der Waerden lower
bounds), an exhaustive 0-1 check (sorting networks), a design-table cell (covering arrays), an
algebraic identity (matrix multiplication schemes), a graph certificate (Ramsey witnesses) and an
analytic bound computed exactly (minimum overlap). All six are open-ended searches where any
amount of work can be spent and every step forward is a file the checker can judge.

The six task files use `riskTier: medium`. The content is mathematics with no harmful use, which
alone would be `low`; `medium` because, before H0, a result's integrity rests on a person's check
on return rather than on an automatic statement guard, as for the first H0 problem
(`atltuae-first-solution-038`).

## Folder layout

```
problems/
  .gitignore            keeps __pycache__ and *.pyc out of commits
  verify_all.py         re-runs every checker's tests and every result file (for the person)
  <id>/
    PROBLEM.md          the problem record (below); owner's file
    check.py            the checker; owner's file
    test_check.py       the checker's tests; owner's file
    examples/
      good.txt          a small result the checker must accept
      bad.txt           a small result the checker must reject
    work/               the only folder the working agent writes
      NOTES.md          resume point first, then results and what was tried
      results/          one result file per instance, best so far
      search/           the agent's search code (Python, standard library)
      state/            checkpoints the search can restart from (each under 5 MB)
```

A problem large enough to give several agents separate work at once is split into **units**,
each with its own task and its own folder `work/<unit>/` holding the same four entries
(`NOTES.md`, `results/`, `search/`, `state/`). Units of one problem never share a file.
`verify_all.py` finds every `results/` folder under `work/`.

This layout is a subset of the plan's (*Hard problems*, *Layout*): `PROBLEM.md`, `notes/`, `check`
and `work/` are kept, and `ORDERS.md`, `assign.json`, `tasks/` and `problems/ledger.json` are left to
H0, because a batch has no split tree and no reservations. When H0's record format
(`atltuae-problem-record-026`) lands, each batch problem is migrated to it by a person.

## The problem record: `PROBLEM.md`

| Section | Content | Who writes it |
|---|---|---|
| Title, state, kind, expected length | `draft` until merged; the kind of certificate; an honest length | Drafter |
| Statement (verbatim) | The exact public sentences that state the problem, quoted, with the source URL, its licence and the retrieval date | **The owner, at admission.** Never the working agent |
| What the checker decides | The precise claim `check.py` certifies, in our words (MIT), and what a pass proves. Where a pass proves the problem's claim only through a published result, that result is named and its sentence is quoted in the statement | Drafter; reviewed by the owner |
| Instances and progress | The result files, the order instances are worked in, and what counts as progress | Drafter |
| Reference values | Published values the drafter recalls, every one marked **to confirm**; the owner copies the current ones at admission | Drafter, then owner |
| Result file, Checker | The file format and limits; the checker's exact output and its tests | Drafter |
| Working rules | A pointer to this document | Drafter |

**The working agent is never told that a problem is unsolved.** Reference values are marked as
recalled and unconfirmed, and the task text asks for results, not records.

**The quotation must be under a licence this repository may use.** The repository is MIT and may
build only on MIT, CC0-1.0, CC-BY-4.0, Unlicense or evidenced public-domain inputs. Most sources
for these problems are Wikipedia (CC BY-SA 4.0) or pages whose licence is not recorded. Each
exemplar names its source and marks the licence **to confirm**. The owner either confirms that
a short attributed quotation is acceptable or quotes a source under one of the five, before
merging. A problem whose statement cannot be quoted from a usable source is not admitted.

## Result files

A result file is ASCII text (CRLF is accepted as LF). It has a header of `key: value` lines,
the first being `problem: <id>`, then a blank line, then the certificate. The header holds exactly
the keys the problem's checker names: no fewer, no more, none repeated. Every claimed quantity
(size, depth, rank, bound, `n`) is in the header, and the checker recomputes it and refuses a
mismatch, so a file cannot claim more than its certificate shows. Each file is self-contained:
it can be judged alone, in any order, on any machine, with no other file.

Results are not JSON because Prettier checks every JSON file in the repository and large
certificates would fail `pnpm lint` unless an agent formats them; plain text avoids that.

## The checker contract

```
python -I -B problems/<id>/check.py <result-file>
```

| Exit | First and only line on stdout | Meaning |
|---|---|---|
| 0 | `PASS <id> <key>=<value> ...` (exact form in each `PROBLEM.md`) | The certificate is valid and every claimed quantity is exactly right |
| 1 | `FAIL <id> <reason>` | The file is well formed and the claim is false (with a counterexample where one exists) |
| 2 | `ERROR <id> <reason>` | The file cannot be judged: unreadable, malformed, for another problem, or outside the checker's limits; also a wrong number of arguments |

Any unexpected exception inside the checker is caught and reported as `ERROR <id> internal:
<type>` with exit 2, so a fault in the checker can never read as a pass.

What every checker must do, and the exemplars do:

- **Decide, not estimate.** Exact integer or rational arithmetic; exhaustive verification of the
  certificate (every progression, every 0-1 input, every column set, every tensor entry, every
  clique). No sampling, no floating point in a verdict.
- **Prove what it says and no more.** The `PASS` line states the bound proved (for example
  `bound=W(2,4)>=35`). Where the link from that bound to the problem rests on a published result
  (the minimum overlap problem), the checker says so in its docstring and `PROBLEM.md` quotes it.
- **Stay standalone.** One file, standard library only, no imports from the repository, so a
  person can run it from a fresh clone of the default branch.
- **Bound its own work.** Each checker refuses inputs past stated limits (file size and an
  instance-size limit) so verification stays at seconds to minutes.
- **Come with tests** in `test_check.py`, run by `python -I -B -m unittest discover -s
  problems/<id>`: the known-good file passes with the exact expected line; the known-bad file
  fails; tampered variants (a changed certificate, an overstated claim, a missing, extra or
  repeated header key, another problem's id, out-of-range values, an empty file) never pass;
  a CRLF copy still passes; and on random small inputs the checker agrees with a separately
  written naive method.

## Partial results and resuming

- **One file per instance, best so far.** `work/results/<instance>.txt` is replaced when a
  better certificate is found; git history keeps the earlier ones.
- **Commit at once.** The agent runs the checker on each new result and commits it as soon as it
  passes, before searching further. A run cut off a minute later loses nothing judged.
- **`work/NOTES.md` starts with the resume point**: the instance in hand, the checkpoint in
  `work/state/` to load, and the exact command that continues. Below it, a table of results with
  each checker line verbatim, and an entry per approach tried (what, how long, what it gave,
  why it stopped). An agent's view that an instance is infeasible is a note, never a stop: only
  the cap and a person end work on a problem (as the plan's *Hard problems* says).
- **Checkpoints are untrusted.** Nothing in `work/state/` or `work/search/` is ever evidence;
  only a result file that passes the default branch's checker is.

## What the working agent may and may not change

| May | May not |
|---|---|
| Create and change anything under `problems/<id>/work/` (or its unit folder) | Change `PROBLEM.md`, the statement or its source or licence |
| Write and run search programs there, in Python with the standard library | Change `check.py`, `test_check.py` or `examples/`, or add a second checker |
| Commit on its own branch and open one pull request | Touch any other problem's folder, any other task, any file outside its folder |
| Stop at the run's cap with everything committed | Use the network, install packages, or send anything outside this repository |
|  | Call a result new, a record, solved or open, in any file or in the pull request |

Before H0's statement guard exists (`atltuae-statement-guard-029`), nothing enforces the right
column automatically: the person checks it on return (below). A pull request that breaks it is
closed unmerged, whatever its results.

## What each pull request must contain

1. A diff that touches only `problems/<id>/work/` (or the unit folder).
2. The checker's output for every result file, verbatim, and the test suite's result, each run
   in the sandbox on the pull request's head.
3. The resume point and the list of what was tried (a copy of `work/NOTES.md`'s top).
4. The run's time and tokens as the platform reports them, and the cap.
5. The disclosure line that it was AI-assisted, and the sentence: *Not to be merged until a person
   has re-run the checker from the default branch's copy.*
6. No claim of novelty, of a record or of a solution.

## How a person verifies on return

For each batch pull request:

1. Check the diff stays inside the problem's `work/` folder:
   `git diff --stat origin/main...<branch>` lists only `problems/<id>/work/...` paths.
2. Check out the branch, then restore the default branch's checker over it, so the checker
   cannot be the pull request's: `git checkout origin/main -- problems/<id>/PROBLEM.md
   problems/<id>/check.py problems/<id>/test_check.py problems/<id>/examples`.
   `git status` must then show no change to those paths (if it does, the pull request altered
   them: close it).
3. Run `python -I -B problems/verify_all.py`. Every test suite must say `ok` and every result
   line must start with `PASS`. Compare those lines with the ones quoted in the pull request.
4. Only now compare each bound with the current published value, from the source in
   `PROBLEM.md`. A bound that beats it is a candidate result: it is published as solved or
   improved only after a second person re-runs step 3 on a clean machine (the plan's rule), and
   anything sent to a table's maintainer follows the guest rules (consent first, their policy
   read and recorded, and no submission where the destination bans AI-generated contributions).
5. Merge, or close with the reason. Merging records the results; it does not publish them.

## Proposed amendment to PLAN.md (for the owner to accept or reject)

> **PROPOSED, not in force.** To be added to *Hard problems* in `PLAN.md` if the owner accepts it.
>
> **Batch work before H0.** Until milestone H0 is complete, problems may be worked unattended
> only as a *batch* defined by `docs/problem-batch.md`, under these terms:
>
> - **Allowed:** a person admits a batch by merging it; each problem is independent (no `after`
>   on an undone task, its own folder, no shared file); an agent works it inside the platform's
>   sandbox, with no network, within the run's cap, writing only to its problem's `work/` folder;
>   each result is a file judged by a standalone Python checker that was merged with the batch;
>   each task ends in a pull request that nobody merges until a person has verified it.
> - **Still refused:** publishing anything; calling any result *solved*, *new* or *a record*
>   until a person has re-run the checker from the default branch's copy, and a second person has
>   done the same before it is published; sending anything to another project; admitting a
>   problem whose statement is not quoted exactly, with its source and a licence this repository
>   may use; any change by the working agent to a statement, a checker, a checker's tests or
>   examples; any `high` risk-tier problem; any problem in the excluded fields (health, climate
>   and environment, civic and law, language and culture); proof-assistant output as a verdict.
> - **Ends:** when H0 is complete, batch problems are migrated to H0's problem record and ledger
>   and these terms lapse.

## What this cannot do, and what is not confirmed

- **The verbatim statements are not in the exemplars.** The drafter had no network and does not
  invent quotations; each `PROBLEM.md` has a marked slot the owner fills before merging, with the
  retrieval date. Until it is filled the problem is not admissible.
- **Licences are unconfirmed** for every source named (see each `PROBLEM.md` and the candidates
  table). Wikipedia text is CC BY-SA 4.0, which is not on the MIT input list.
- **Open-problem status and every reference value are unconfirmed.** They are recalled, marked
  *to confirm*, and kept from the working agent as facts.
- **How long one task runs is not settled here.** The tasks ask the agent to keep searching to the
  cap and commit as it goes, but the agent decides when to stop, and whether the run allows
  sessions of hours is a platform setting this document does not establish. Six tasks are six
  runs. To fill many days, the owner admits more units per problem (each its own task and
  folder) or more problems from the candidates list.
- **Pure Python is slow for search.** The checkers are fast; the searches will be 10 to 100 times
  slower than compiled code. Whether the sandbox has a C compiler is not confirmed; the tasks do
  not rely on one.
- **No CI runs the checkers.** The repository's CI runs pnpm build, test and lint only, so the
  plan's "check passes in CI" is replaced, for a batch, by the person's re-run in step 3.
- **The statement guard does not exist yet.** Until `atltuae-statement-guard-029` is built, a
  pull request that edits a checker is caught by the person's step 2, not automatically.

## Acceptance

| AC | Case | Required evidence |
|---|---|---|
| AC-B01 | Every exemplar checker accepts its known-good file with the exact documented line and exit 0 | `python -I -B -m unittest discover -s problems/<id>` passes for all six (the `test_known_good_passes_with_exact_output` test) |
| AC-B02 | Every exemplar checker rejects its known-bad file with exit 1 | The same suites (`test_known_bad_fails`) |
| AC-B03 | No tampered variant passes: changed certificate, overstated claim, missing, extra or repeated key, another problem's id, out-of-range values, empty file | The same suites (`test_tampered_variants_are_refused`, 12 or 13 variants each) |
| AC-B04 | Each checker agrees with an independently written naive method on random small inputs | The same suites (`test_agrees_with_*`) |
| AC-B05 | The six task files are valid tasks with no `after`, `riskTier` `medium`, no `performedBy`, and acceptance criteria that name the checker and its `PASS` line | The platform's `validateTask` on each file, and a reading of the files |
| AC-B06 | No two batch tasks can write the same file | Each task's `output` is its own `problems/<id>/work/`; a reading of the six files |
| AC-B07 | A person can verify every result from the default branch alone | `python -I -B problems/verify_all.py` run on a checkout with a result file added, printing the checker's `PASS` line and `all passed` |
| AC-B08 | Each statement is quoted verbatim with source, licence and retrieval date before admission | **Not met by this draft**: the quotations are owner's slots, filled before merging |
| AC-B09 | Each source's licence permits use in this MIT repository | **Not met by this draft**: every licence is marked to confirm |
| AC-B10 | A run cut off at any time keeps every passing result | The task criteria (commit on each pass; resume point first in `work/NOTES.md`); shown only when a real run is cut off, which has not happened |
| AC-B11 | An unattended run actually works a batch task for hours in the sandbox | **Not shown**: no batch task has been run |
