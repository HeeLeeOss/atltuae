# Problem batch: independent problems for unattended work

> Status: merged by the owner on 2026-12-24, which admitted every problem and instance in it.
> Corrected the same day after the first real task (pull request 15). One line of the proposed plan
> amendment and one of its waivers are marked **CHANGED**: the owner accepted them on a statement
> that was false, "no network", so they need accepting again.
> A second wave of five problems is **proposed, not admitted**: see
> [Second wave, proposed](#second-wave-proposed). The counts elsewhere on this page are the first wave's.

The owner is away from 2026-12-28 and wants this repository's problems worked while nobody can
merge. This document defines a **batch**: independent problems, admitted together by a person
before leaving, each split into **instances**, each instance a task worked by an unattended agent
in the platform's sandbox, each result left as its own pull request that nobody merges until a
person is back and has judged it with the default branch's checkers. It also proposes the plan
amendment that allows this before milestone H0 exists, with each waiver stated.

Six problems are under `problems/`, with **145 task files** (`tasks/atltuae-batch-*.json`, one per
instance, written by `problems/make_tasks.py`; the six shipped examples get none, because copying
the example would meet the task). Further candidates are in
[`problem-batch-candidates.md`](problem-batch-candidates.md).

## What makes a problem fit a batch

| Rule | Why |
|---|---|
| One task per instance, with no `after` | A task waiting on an undone task is not served, nothing merges while the owner is away, and a task with an open pull request is not served again; volume comes from the number of tasks |
| Each task writes only inside `problems/<id>/work/<instance>/` | No two tasks share a file, so any order of launches and any set of unmerged pull requests is safe |
| `riskTier: medium`, no `performedBy` | `high` and person tasks are never built unattended. Nothing here is `low`, because low-risk work can be merged by a run with nobody present |
| Statement, data and checker are in the repository | A task must not use the network, and the sandbox cannot reach the sources ([what it can reach](#what-the-sandbox-can-reach)) |
| The checker is plain Python 3, standard library only | The sandbox starts with Python 3 and git, and without Node, npm or pnpm. A task must not install them |
| Partial progress is a file the checker can judge | A launch is capped ([how long](#how-long-a-launch-lasts)) and can be cut off at any moment |
| Calibration first | An instance whose answer is known shows that a search method works before it is pointed at an open one; calibration tasks have priority `high`, open ones `medium` |
| Proof-assistant output is advisory only | No axiom audit exists here yet |

## How long a launch lasts

| Kind | The task says | The platform must allow |
|---|---|---|
| Calibration | About one hour. The first ones took about 6 minutes | One hour, ignite's own cap |
| Open | Up to six hours, with at least three methods that differ in kind | Seven hours: `hoursPerTask` 8 in an away run, or `-AgentTimeoutSec 25200` when a person starts ignite |

The first two open instances (pull requests 30 and 33) were told "about one hour". They worked for about 20
and 42 minutes and matched the best published value without improving on it. The first noted that a
different method might be a better use of a launch than more of the same.

**An agent that is still working when the platform's cap is reached is ended, its work is held for a
person, and no pull request is opened.** So do not serve open instances with ignite's own cap of one hour,
and the task tells the agent to finish an hour before the cap. A launch also has a cap of 150 turns,
which the hours do not change, so the task tells the agent to let searches run long.

## What the sandbox can reach

**It is not cut off from the network.** Established on 2026-12-24 from the platform's code and the
sandbox provider's log of the first real task (pull request 15). The sandbox refuses every host
except those on an allow-list. For this project an agent could reach, for its whole session:

| Host | Opened by |
|---|---|
| Its model vendor's hosts | Needed for the agent to run |
| `deb.debian.org`, `dhi.io` | The sandbox provider's own kit for the agent |
| `registry.npmjs.org` | The platform, because this project has a pnpm lockfile; it is not closed again |

GitHub and every host not listed were blocked. In that run the agent installed Node through apt and
pnpm from the npm registry, to run the JavaScript checks: 131 requests to the npm registry and 2
each to the Debian and Docker hosts were allowed, and one to github.com was blocked.

What follows:

- An agent **can fetch and run packages** from those hosts, so code that nobody here has reviewed
  can run in the sandbox.
- Those hosts are **a possible way out for data**: whatever the agent can read, it could send there.
- What it cannot do is reach GitHub or a host that is not listed.

A batch task must not use the network or install packages, and its text says so. **That is a rule for
the agent. Nothing enforces it today**, and neither CI nor `verify_all.py` can see that it was
broken.

## The six problems and their instances

| Problem | Kind | Calibration | Open | Honest expectation |
|---|---|---|---|---|
| `vdw-lower-bounds` | colouring certificate | 6 | 16 | Calibration reachable; the classical open cells have stood since 1979 to 2009, the k = 3 cells moved in December 2026 |
| `sorting-networks` | exhaustive 0-1 check | 12 | 17 | Calibration reachable for small n; open sizes are hard; 14 and 15 can save at most one comparator if a 2026 preprint holds |
| `covering-arrays` | design-table cells | 13 | 25 | The likeliest place for a genuine improvement: many cells, few searchers |
| `matmul-rank` | exact algebraic identity | 11 | 27 | Calibration reachable for the 2 x m x p formats; open formats are actively searched by large efforts |
| `ramsey-witnesses` | graph certificate | 5 | 9 | Calibration reachable; open bounds are very hard |
| `min-overlap` | exact analytic bound | 3 | 1 | **Calibration problem.** A record is not expected from pure Python |
| **Total** | | **50** | **95** | 145 tasks |

A separate proposal, [Erdős problems](erdos-problems.md), adds five more problems (17 tasks) drawn
from erdosproblems.com, with extra rules; it is not part of the totals above.

The values to reach, their status (exact, reported exact, best known, published), source and date
are in each problem's `instances.tsv`. The statements, sources and licences are in each
`PROBLEM.md`. Everything was read on 2026-12-24 and moves weekly; re-check on the day of admission.

## Second wave, proposed

> **PROPOSED on 2026-12-25, not admitted.** The owner admits it by merging it. Until then none of the
> five problems below is part of the batch.

Five more problems in the same format, with **57 task files**. Every rule on this page applies to
them unchanged: folder, checker contract, launch lengths, what the agent may change, and how a
person and CI judge a result. If the owner admits them, the batch has 11 problems, 202 task files
and 142 open instances. The cap in the amendment below names the 145 tasks of the first wave, so
**admitting this wave also raises that cap to 202 tasks and at most 202 open pull requests**, and the 47
new open instances add at most about 282 hours of agent time.

| Problem | Kind | Calibration | Open | Honest expectation |
|---|---|---|---|---|
| `snakes-and-coils` | induced path or cycle in a hypercube | 2 | 10 | A search from nothing will probably end below the published lengths, which were built up from earlier long snakes; several moved in the last week |
| `degree-diameter` | graph certificate | 2 | 10 | Small cells have had much search; one more vertex is a large step there |
| `autocorrelation-sequences` | exact integer objective | 2 | 10 | The published values at odd lengths are mostly symmetric sequences, which a small search can approach; there is no single maintained table, so a pass needs a fresh look at the literature |
| `covering-designs` | design-table cells | 2 | 10 | Small enough for local search to come near; the ten values have stood since 1996 to 2006 |
| `schur-partitions` | colouring certificate | 2 | 7 | Known rules give good colourings quickly; the published ones are recent and strong |
| **Total** | | **10** | **47** | 57 tasks |

**What was checked on 2026-12-25.** Each value was read at the source that the problem's
`instances.tsv` names. For each of the 47 open instances the author converted a published certificate
to the result format, and the new checker printed `MATCHES`. The converted files and the conversion
script are not in the repository, so repeating this means fetching and converting these again:

| Open instances | Where the certificates are published |
|---|---|
| `snakes-and-coils`, all 10 | `snake-in-the-box/` and `coil-in-the-box/` in the certificates folder of Leaps in Bounds, <https://github.com/daniel-munro/leaps-in-bounds/tree/3f4b1cdb0c0f8c8a50927af7392a52414fe8d138/certificates>. Coils 12 and 13 are there as `coil-in-the-box-12-lower-1480.txt` and `coil-in-the-box-13-lower-2956.txt`, added on 2026-12-24 |
| `degree-diameter`, all 10 | `degree-diameter/` in the same folder |
| `covering-designs`, all 10 | `covering-design/` in the same folder |
| `schur-partitions`, all 7 | `schur/` and `weak-schur/` in the same folder |
| `autocorrelation-sequences`, lengths 83, 96, 101, 105, 117, 121 and 122 | <https://github.com/thearn/binary-autocorrelation/blob/181bfffa038b1113443d3c28a6cb58da94272635/data/best-known.json> (as run lengths) |
| `autocorrelation-sequences`, lengths 99, 107 and 113 | `99.json`, `107.json` and `113.json` in <https://github.com/discoveryathome/labs/tree/1e65ddd66191355ba5fd86b9788d6c02e9329a82/data/witnesses>, which names arXiv 2504.00987 v2 as their source |

Short pure-Python searches, also not kept, reported reaching each of the ten calibration values in
under a minute. **Only the results for `S-4` and `WS-4` went through the new checker**; the other
eight were judged by the search's own test. For open instances **no search was run**: whether a
launch can reach a published value is not shown.

**Terms.** All quotations are from MIT-licensed sources. Values are cited as facts from pages that
state no licence (the snakes and coils records page, the degree and diameter table), from GPL-2.0 files
(old autocorrelation tables), from CC BY 4.0 sources and from arXiv papers. No table, witness or code
is copied. **The owner confirms this by merging.**

**Values move.** Snakes and coils, graphs and Schur colourings all moved in December 2026. The records
should be compared with <https://leapsinbounds.org> again on the day of admission. To recheck first:

- **`coil-12` (1480) and `coil-13` (2956): the sources disagree.** Only Leaps in Bounds has these values,
  since 2026-12-24; <https://www.minortriad.com/snake/> still shows 1468 and 2932. The higher value is
  recorded.
- `snake-12` and `snake-13`, which moved on 2026-12-22, and `S-6`, which moved on 2026-12-12.
- The Schur and weak Schur values, which rest on one maintained source.
- The autocorrelation values, for which no single maintained table was found.

**What was left out**, and why, is in each `PROBLEM.md`: all-or-nothing cells, cells known to need
large computing clusters, and cells where the sources disagree or a trivial change already beats the
published value.

| AC | Case | Required evidence |
|---|---|---|
| AC-W01 | Each new checker meets AC-B01 to AC-B05 | `python -I -B problems/<id>/test_check.py` for the five (18 tests each: the 16 above, a sweep of one-element changes, and oversized input) |
| AC-W02 | First-wave task files are unchanged, and the new ones equal the generator's output | `git diff` against `main` shows no changed file in `tasks/`; `test_batch.py` |
| AC-W03 | The platform accepts the new task files | **Not shown**: the platform's `validateTask` was not run on them |
| AC-W04 | An unattended launch works a second-wave task | **Not shown** |
| AC-W05 | The use made of each source is acceptable | **Not met by this draft**: the owner confirms the terms above |

## Folder layout

```
problems/
  .gitignore          keeps __pycache__ and *.pyc out of commits
  verify_all.py       judges a pull request's commit with the default branch's checkers (for the person, and CI)
  test_verify_all.py  shows verify_all.py runs nothing from the branch and refuses changed checkers
  make_tasks.py       writes one task file per instance from the records
  test_batch.py       records well formed, no statement left unfilled, tasks equal the generator's
  <id>/
    PROBLEM.md        the problem record: statement in our words, quotation, sources, licences
    instances.tsv     every instance: kind, status, value to reach, source and date
    check.py          the checker; reads instances.tsv beside itself
    test_check.py     the checker's tests
    examples/
      good/<instance>.txt   a result the checker must pass
      bad/<instance>.txt    a result the checker must fail
      hostile.b64           files from the adversarial review, with the verdict each must get
    work/<instance>/  the only folder that instance's task writes
      NOTES.md        resume point first, then what was tried
      results/<instance>.txt   the best result so far: the only file judged
      search/         search code (Python, standard library); never judged, never run by a person
      state/          checkpoints (each under 5 MB); never trusted
```

Only `problems/<id>/work/<instance>/results/<instance>.txt` is ever judged. No other file under
`work/` may have "result" in its path.

## The problem record

`PROBLEM.md` holds: the definition in the project's own words; a short quotation with its full
citation, URL and licence, only where the source's licence allows it (sources with no stated
licence are cited, not quoted); where the values come from; the retrieval date; what the checker
decides and what a pass proves; the instances and their status in prose; the result-file format
and the checker's limits. `instances.tsv` holds the same instances as data:
`instance, kind, status, best, source` (tab separated).

Licences: Leaps in Bounds (MIT) is quoted for four problems, and arXiv papers under CC BY 4.0 for
the others or beside it. CC BY 4.0 is not on the platform's input list for MIT `ai-full` projects;
this repository is not `ai-full`, and the quotations are one or two sentences with citation, but
**the owner confirms this before merging**. Tables from pages with no stated licence (the survey of
small Ramsey numbers, the covering-array repository, the sorting-network list, the matrix
multiplication catalogue) are cited, never copied.

**The working agent is never told a problem is unsolved as fact.** Open instances are described as
"the best published value", with its date.

## The checker contract

```
python -I -B problems/<id>/check.py <path>/<instance>.txt
```

| Exit | The one line on stdout | Meaning |
|---|---|---|
| 0 | `PASS <id> <instance> IMPROVES <old> -> <new>` | Valid, and better than the value in `instances.tsv`. Open instances only |
| 0 | `PASS <id> <instance> MATCHES <value>` | Valid, and equal to it (the goal of a calibration task) |
| 0 | `PASS <id> <instance> REACHES <value> (this file: <new>)` | Calibration only: at least as good as a published value to reproduce. Never a new result. For a value recorded as an optimum it means *better than the optimum*, so the record or the checker is wrong: a person looks |
| 3 | `VALID-BELOW <id> <instance> <value> (this file: <new>)` | Valid, and weaker than it. **Not a pass**, for a task, for `verify_all.py` or for CI (P) |
| 1 | `FAIL <id> <reason>` | Well formed, and the claim is false (with a counterexample) |
| 2 | `ERROR <id> <reason>` | Cannot be judged: malformed, wrong name, instance not in the record, past a limit, or any internal fault |

(P) marks a choice made in this draft, for the owner to confirm or change.

Every checker:

- **Decides, not estimates:** exact integer or rational arithmetic, every case checked.
- **Reads the value to beat from its own record**, `instances.tsv` beside it, never from the
  result file; the person's and CI's runs use the default branch's copy of both.
- **Requires the file's name to match its contents** (a W(2,4) colouring named `W-2-9.txt` is an
  `ERROR`) and **refuses instances not in the record** (a 1 x 1 x 1 product, a one-vertex graph). A
  trivial file for an instance that is in the record (a colouring with `n: 1` for W(2,3)) is true
  and useless: it gets `VALID-BELOW`, exit 3, never a `PASS`.
- **Refuses any byte outside printable ASCII** (escape codes, NUL, form feed, tab) and **never
  echoes the file's contents**, so no file can make an `ERROR` display as a `PASS`.
- **Bounds its own work** with limits stated in `PROBLEM.md` (seconds, not minutes); past a limit
  is `ERROR`, never a verdict.
- **Is standalone:** one file, standard library, no imports from the repository.
- **Has tests** (`python -I -B problems/<id>/test_check.py`, 16 each): the good example passes with
  the exact line; the bad example fails; the verdict follows the record, only an open instance can
  print `IMPROVES`, and `VALID-BELOW` is not a pass; an instance not
  in the record and a mismatched name are errors; control characters are refused and never echoed;
  a CRLF copy passes; 11 to 13 tampered variants never pass; every hostile file from the review
  gets its recorded verdict; for each `# verdict` line, a copy of the checker with that line
  disabled passes a case the real checker fails (so deleting a check cannot go unnoticed); and on
  random small inputs the checker agrees with a separately written naive method.

## Partial results and resuming

- **One file per instance, best so far:** replaced when better; git history keeps earlier ones.
- **Commit at once:** each passing result is committed before the search goes on.
- **`NOTES.md` starts with the resume point:** the checkpoint in `state/` and the exact command that
  continues; then each approach tried, how long it ran, what it gave.
- **Failing to improve is an acceptable outcome** when reported honestly: `NOTES.md` says so,
  keeps any weaker valid result with its checker line (a `VALID-BELOW` line is evidence of work, not a pass), and lists what was tried.
- **Checkpoints and search code are never evidence.** Only a result file judged by the default
  branch's checker is.

## What the working agent may and may not change

| May | May not |
|---|---|
| Create and change anything under its own `problems/<id>/work/<instance>/` | Change `PROBLEM.md`, `instances.tsv`, `check.py`, `test_check.py` or `examples/` |
| Write and run search programs there, in Python with the standard library | Touch another instance's folder, another task, or any file outside its folder |
| Commit on its own branch and open one pull request | Use the network, install packages, or send anything outside this repository (a rule only: [nothing enforces it today](#what-the-sandbox-can-reach)) |
| Stop at the launch's cap with everything committed | Call a result new, a record or solved, in any file |
| Run its problem's `check.py` and `test_check.py` | Run the repository's JavaScript checks (CI does) or `verify_all.py` (it must ask the GitHub remote, which the sandbox cannot reach) |

## What each pull request must contain

The platform writes the pull request's description, and the acceptance sweep is shown the diff and
not the description. So everything asked of the agent is in the diff, which lies inside
`problems/<id>/work/<instance>/` only, and the rest is in that folder's `NOTES.md`:

1. The resume point and what was tried, for how long, and what it gave.
2. The checker's line for the result, exactly as printed.
3. The `test_check.py` command and its result.
4. The statement that the work was AI-assisted and is not to be merged until a person has run
   `problems/verify_all.py` from the default branch.
5. No claim that a result is new, a record or solved.

## How a result is judged: CI and the person

**Nothing from a result branch is ever executed or imported.** The person's verification and CI
both run the **default branch's** `problems/verify_all.py`, which reads the result branch only as
bytes.

**CI** (`.github/workflows/problems.yml`, on `pull_request`): checks out `main` only, without
credentials, and fetches the pull request's head commit as git objects, never as files. It runs
`problems/verify_all.py FETCH_HEAD --expect <head commit>`, then the tests of `main`'s own checkers,
records, task files and `verify_all.py`. By what the pull request changes:

| The pull request changes | CI |
|---|---|
| Result files, and nothing outside `problems/<id>/work/` | Judges the changed result files; red unless every one is a PASS |
| Files under `work/` **and any other path** (a record, a checker, `verify_all.py`, a task, the workflow) | Red, naming the other paths |
| A misplaced, linked or deleted result file | Red |
| Notes, search code or state only (an honest "no improvement") | Green, saying `NOTHING WAS JUDGED` |
| Nothing under `work/` (a maintainer's change) | Reported as "not a results pull request", `NOTHING WAS JUDGED`. The tests that ran were `main`'s copies, so **the change itself was not tested**: a person runs the tests of `problems/` on it |

Read-only token, no secrets, no `pull_request_target`, actions pinned by the same commit as the
existing workflow. The pull request that first adds `problems/` has no checkers on `main`: the job
warns that nothing was judged and that its green mark means nothing.

**A person must read any change to `.github/workflows/problems.yml` itself.** On `pull_request`,
GitHub runs the pull request's own copy of the workflow, so a pull request that edits it can make
the check do nothing and still show green. CI cannot guard against that.

**The person**, for each batch pull request, in a clean checkout of the default branch. Copy the
full head commit from the pull request's page (its last commit):

```
git switch main
git pull --ff-only origin main
git fetch origin pull/<number>/head
python -I -B problems/verify_all.py --pull-request <number> --expect <full head commit>
```

That is the whole check: the pull request is never checked out. The first line and the last name the
pull request and the commit that was judged. Exit 0 means every changed result passed, or that the output says
`NOTHING WAS JUDGED`; 3 means nothing worse than VALID-BELOW; 1 means a FAIL, ERROR, NOT JUDGED or
UNEXPECTED file, or work files changed together with anything else; 2 means it refused. Then:

- For `IMPROVES`, compare with the current published value (it may have moved since the record was
  written). A result is published as improved only after a second person repeats the check on a
  clean machine, and anything sent to a table's maintainer follows the guest rules (consent first,
  their policy read and recorded, nothing to destinations that ban AI-generated contributions).
- Merge, or close with the reason. Merge only while the pull request's last commit is still the one
  judged (`gh pr merge --match-head-commit <full head commit>` enforces it). Merging records the
  result; it does not publish it.

`verify_all.py` reads results **from git's objects for that one commit**, never from files in a
folder, so an uncommitted file, or what an earlier pull request left behind, cannot be judged. It
**refuses** (exit 2) when:

- `--expect` is not a full commit, was not fetched, or is not the commit the remote now gives as the
  head of that pull request (or there is no such pull request);
- it cannot ask the remote `origin` now where its default branch is (offline is a refusal);
- this checkout is not at exactly that commit, or is not clean;
- the bytes of any file in its `problems/`, apart from `work/`, differ from that commit's, even if
  git was told to ignore the change.

The local name `origin/main` is not used, because it can be stale or rewritten. The output shows the
remote's address: read it, since a changed `origin` setting is the one thing it takes on trust. It
cannot protect against running a pull request's own *edited copy of `verify_all.py`*, which could
print anything: always start it from the default branch.

It copies only files at exactly `problems/<id>/work/<instance>/results/<instance>.txt`
with a known id and instance, as plain files in that commit, into a fresh temporary folder, runs each checker as `python -I -B
<absolute path to the default branch's check.py> <copy>` from an empty working folder with a
timeout (300 s; past it the result is NOT JUDGED), and escapes every byte outside printable ASCII
in what it prints. `problems/test_verify_all.py` plants `sitecustomize.py`, `usercustomize.py`,
`work/__init__.py`, `work/conftest.py`, `work/check.py`, `results/check.py`, `results/re.py`,
`results/os.py` and branch copies of `check.py`, `test_check.py` and `verify_all.py`, each of which
would leave a marker if run, and shows that none runs. It also replays a
good file left uncommitted over a false committed result, a lowered value to beat behind a rewritten
local `origin/main`, a stale checkout, a forgotten second fetch, a wrong or
shortened `--expect`, and a pull request number that has another head or does not exist.

## Proposed amendment to PLAN.md (for the owner to accept or refuse, line by line)

> **PROPOSED, not in force.** To be added to *Hard problems* in `PLAN.md` if the owner accepts it.
>
> **Batch work before H0.** Until milestone H0 is complete, problems may be worked unattended only
> as a *batch* defined by `docs/problem-batch.md`:
>
> - **Allowed:** a person admits a batch by merging it; each instance is its own task with no
>   `after` on an undone task and its own folder; an agent works it in the platform's sandbox,
>   within one launch (about one hour for calibration, up to six for an open instance), writing only to that folder and told not to use the network
>   or install packages; each result is judged by a standalone Python checker merged with the batch; each task ends in a pull request
>   that nobody merges until a person has judged it with `verify_all.py` from the default branch.
> - **Still refused:** publishing anything; calling any result *solved*, *new* or *a record* until
>   a person has judged it from the default branch, and a second person has done the same before it
>   is published; sending anything to another project; admitting a problem whose statement is not
>   written out with its sources, licences and retrieval date; any change by the working agent to a
>   statement, a record, a checker, its tests or examples; any `high` risk-tier problem; any
>   problem in the excluded fields; proof-assistant output as a verdict.
>
> **CHANGED since the owner accepted it, to be accepted again:** the *Allowed* line said the agent
> works "with no network". That was false: see *What the sandbox can reach* above.
>
> **CHANGED on 2026-12-25, to be accepted again:** the same line, and the cap in the table below, said
> "about one hour" for every task. An open instance may now take up to six hours.
>
> **What this waives from *Hard problems*, and what stands in for each (accept or refuse each):**
>
> | Plan requirement | Waived? | What stands in for it during the batch |
> |---|---|---|
> | Each problem has a **cap** set at admission | Yes, per problem | A cap per task: one launch, of about one hour for calibration and up to six for an open instance, and the platform's own run caps. The batch is closed: at most the 145 admitted tasks, and so at most 145 open pull requests; no task adds tasks |
> | Each problem has a **tripwire** that sends stalled work to a person | Yes | Every launch ends in a pull request a person reads; an open instance whose task fails to improve is not served again (its pull request stays open). The owner may also stop the run after N consecutive pull requests with no passing result (proposed N = 10) |
> | **Action monitor** layers 1 and 3 (a rule check before each action; a scan of the run's record in CI) | Yes, neither is built | **CHANGED since the owner accepted it (it said "no network, no credentials", which is false): to be accepted again.** The sandbox's allow-list. It blocks GitHub and every unlisted host. It leaves open, for the whole session, the model vendor's hosts, `deb.debian.org`, `dhi.io` and `registry.npmjs.org`, so an agent can fetch and run packages from them and could send data out through them. No GitHub credential is inside; the agent's own model login, held by the sandbox provider, is in use there. The rule against using the network and installing packages is told to the agent and **enforced by nothing**, and no one is alerted when it is broken. What still stands: the folder rule checked by the person's diff and by `verify_all.py` and by CI (any result outside its place is UNEXPECTED, and work files changed with any other path fail); nothing from the branch is executed when judging |
> | "**Only the checker's pass in CI**, from the default branch's copy, counts" | **No longer waived** | `.github/workflows/problems.yml` runs `main`'s checkers on each pull request's result files, and fails one that changes work files with anything else. Until the batch is merged `main` has no checkers, so the batch's own pull request is judged by a person. A change to the workflow file is read by a person |
> | **Statement guard** (`atltuae-statement-guard-029`) refusing a change to statement or checker | Yes, not built | CI and `verify_all.py` always use the default branch's records and checkers, so a changed copy in a pull request is never used; CI fails a pull request that changes one together with work files |
> | **A second person's run** before publishing | Not waived | Unchanged |
> | **Problem ledger** and H0 record format | Deferred | `instances.tsv` and `PROBLEM.md`; migrated to H0's record by a person when H0 lands |
>
> **Ends:** when H0 is complete; batch problems are then migrated and these terms lapse.

## What this cannot do, and what is not confirmed

- **Licences.** CC BY 4.0 quotations in an MIT repository, and citing pages that state no licence,
  need the owner's confirmation. Values from such pages are cited facts, not copied tables.
- **Values move weekly.** Several changed in the week before 2026-12-24. Reported-exact values
  rest on preprints or registry entries that were not verified (sorting sizes 13 and 16, matmul
  2x3x4, 2x3x5, 2x4x4, 2x4x5 over Q, 3x3x3 over GF2 and Z). Covering-array cells called open have
  no optimality proof that was found, not a proof that none exists.
- **Launch length.** One launch per task, of up to six hours for an open instance: the 95 open ones are at
  most about 570 hours of agent time if the platform serves them back to back; how many run in parallel is a
  platform setting this document does not establish.
- **Pure Python is slow for search.** Most open instances will end as honest "did not improve"
  reports. Whether the sandbox has a C compiler is not confirmed; no task relies on one.
- **The network rule is not enforced**, and no fix for it exists today
  ([what the sandbox can reach](#what-the-sandbox-can-reach)). The hosts were read from one run; a
  change in the platform, the provider's kit or this project's lockfile can change them.

## Acceptance

| AC | Case | Required evidence |
|---|---|---|
| AC-B01 | Each checker passes its good example with the exact line and fails its bad example | `python -I -B problems/<id>/test_check.py` for all six (16 tests each) |
| AC-B02 | No tampered or hostile file passes; control characters are refused and never echoed | The same suites: tampered variants, `hostile.b64` cases, control-character test |
| AC-B03 | A PASS says whether it improves, matches or falls below the record, read from the default branch's record, and a name that does not match the contents is refused | The same suites: verdict-kind, calibration, missing-instance and name tests |
| AC-B04 | Deleting any verdict check would be caught | The same suites: one disabled-check case per `# verdict` line |
| AC-B05 | Each checker agrees with a separate naive method on random inputs | The same suites |
| AC-B06 | Judging a branch never runs or imports anything from it | `python -I -B problems/test_verify_all.py`: no marker from 14 planted files |
| AC-B06a | Only checkers and values identical to the remote's default branch, asked at that moment, are used | The same file: the rewritten `origin/main`, stale checkout and unreachable remote tests, and the changed, extra, missing, hidden and ignored file cases |
| AC-B06b | The verdict is about exactly the commit the person named, read from git | The same file: the uncommitted-file, `--expect`, forgotten-fetch, pull-request-number and no-folder-mode tests |
| AC-B07 | Results in unexpected places, mismatched names, timeouts, links and deletions do not pass | The same file's tests |
| AC-B08 | Task files are one per instance, independent, `medium`, with calibration first, and equal the generator's output while they are `open` (one task whose pull request was already open is left on its older text) | `python -I -B problems/test_batch.py`; the platform's `validateTask` on all 145 files |
| AC-B09 | No served problem has an unfilled statement; each records sources, licences and the retrieval date | `test_batch.py` (`test_no_served_problem_has_a_pending_statement`) |
| AC-B10 | Each source's licence permits the use made of it here | **Not met by this draft**: the owner confirms CC BY 4.0 quotations and cited pages without a licence |
| AC-B11 | CI judges a pull request's results with `main`'s checkers without running head code, fails mixed pull requests, and says when nothing was judged | The logic: `test_verify_all.py`. The workflow `.github/workflows/problems.yml`: its `judge-results` job passed on pull request 15; its refusals have not been seen on GitHub |
| AC-B12 | An unattended launch works a batch task and leaves a judged result or an honest report | Shown once, for a calibration task: pull request 15 (`CA-t2-k10-v3`, `MATCHES 14`), where a person's `verify_all.py` run printed `judged 1 of 1: 1 PASS`. **Not shown** for an open instance |
