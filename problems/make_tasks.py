"""Generate one task file per instance of every batch problem.

Usage, from the repository root:
    python -I -B problems/make_tasks.py --write   write tasks/atltuae-batch-*.json, remove stale ones
    python -I -B problems/make_tasks.py --check   exit 1 if the files on disk differ from the output

Only task files whose status is `open` are generated. A file with any other
status, or named in IN_REVIEW, is left as it is and not compared.

A row of kind `example` has a shipped file in examples/good/ and gets no task.
A calibration or open row that has one is refused, because copying the example
would meet the task.

The instances, their kind (calibration or open) and the value to reach come from
problems/<id>/instances.tsv, the same record the checkers read. Each task writes
only to problems/<id>/work/<instance>/, has no `after`, and is risk tier medium.
Standard library only.
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASKS = os.path.join(ROOT, "tasks")
PREFIX = "atltuae-batch-"
# Open tasks whose pull request was opened on the older text: not rewritten under it.
IN_REVIEW = {
    "atltuae-batch-ca-t2-k10-v3.json",
    "atltuae-batch-ca-t2-k9-v4.json",
    "atltuae-batch-sort-size-14.json",
}
LAUNCH = "about one hour"
# Shorter than the seven hours after which the platform's away run ends the agent: see docs/problem-batch.md.
OPEN_LAUNCH = "up to six hours"
# How an open instance uses its launch. Calibration tasks take minutes and do not get this.
OPEN_METHOD = (
    "Note the clock time when you begin, look at it before each new search, and finish within six hours: a launch that is cut off opens no pull request. "
    "Do not stop at the first method that fails. Try at least three methods that differ in kind (the same program with other seeds, sizes or a longer run is one method), "
    "and before each new one write into NOTES.md what the last one showed and why the next could do better. "
    "The launch also has a limit of about 150 turns, so let a search run for a long time in the background and wait for it in long steps instead of asking often. "
    "The machine has about 15 GB of memory for all processes together: bound what each search holds, and let each write its checkpoint as it goes. "
    "Stop early only when the goal is met or when you can say in NOTES.md why no method you know is worth the time that is left. "
)


def vdw(instance, best, calibration, optimum):
    r, k = instance.split("-")[1:]
    n = int(best) - 1
    if calibration:
        return (
            "Find from scratch a colouring of 1..%d with %s colours and no monochromatic %s-term arithmetic progression (W(%s,%s) = %s is the %s)"
            % (n, r, k, r, k, best, optimum),
            "MATCHES %s" % best,
        )
    return (
        "Search for a colouring of 1..n with %s colours and no monochromatic %s-term arithmetic progression, for n = %d or more (the best published colouring has n = %d)"
        % (r, k, n + 1, n),
        "IMPROVES %s -> " % best,
    )


def sorting(instance, best, calibration, optimum):
    measure, n = instance.split("-")
    what = "comparators" if measure == "size" else "layers (depth)"
    if calibration:
        return (
            "Find from scratch a sorting network on %s channels with %s %s, the %s" % (n, best, what, optimum),
            "MATCHES %s" % best,
        )
    return (
        "Search for a sorting network on %s channels with fewer than %s %s (the best published value)" % (n, best, what),
        "IMPROVES %s -> " % best,
    )


def covering(instance, best, calibration, optimum):
    t, k, v = (part[1:] for part in instance.split("-")[1:])
    cell = "strength %s, %s columns and %s symbols" % (t, k, v)
    if calibration:
        return (
            "Find from scratch a covering array with %s and %s rows, the %s" % (cell, best, optimum),
            "MATCHES %s" % best,
        )
    return (
        "Search for a covering array with %s and fewer than %s rows (the best published value)" % (cell, best),
        "IMPROVES %s -> " % best,
    )


def matmul(instance, best, calibration, optimum):
    shape, field = instance.split("-")
    n, m, p = shape.split("x")
    fields = {"Q": "the rationals", "Z": "the integers", "GF2": "GF(2)"}
    what = "a bilinear scheme over %s for an %s x %s times %s x %s matrix product" % (fields[field], n, m, m, p)
    if calibration:
        return ("Find from scratch %s with %s products, the %s" % (what, best, optimum), "MATCHES %s" % best)
    return (
        "Search for %s with fewer than %s products (the best published value)" % (what, best),
        "IMPROVES %s -> " % best,
    )


def ramsey(instance, best, calibration, optimum):
    s, t = instance.split("-")[1:]
    n = int(best) - 1
    if calibration:
        return (
            "Find from scratch a graph on %d vertices with no clique of %s vertices and no independent set of %s (R(%s,%s) = %s is the %s)"
            % (n, s, t, s, t, best, optimum),
            "MATCHES %s" % best,
        )
    return (
        "Search for a graph on %d vertices with no clique of %s vertices and no independent set of %s (the largest published has %d)"
        % (n + 1, s, t, n),
        "IMPROVES %s -> " % best,
    )


def overlap(instance, best, calibration, optimum):
    if calibration:
        return (
            "Reproduce, by your own search, a step function h whose exact overlap value M(h), rounded up to the published precision, is at most the published %s. This is calibration: a new record is not expected from this machine"
            % best,
            "REACHES %s " % best,
        )
    return (
        "Search for a step function h whose exact overlap value M(h) is below the best accepted %s. A record is very unlikely from pure Python; report honestly how close the search came"
        % best,
        "IMPROVES %s -> " % best,
    )


def snakes(instance, best, calibration, optimum):
    shape, d = instance.split("-")
    what = "a %s in the %s-dimensional hypercube" % (shape, d)
    if calibration:
        return ("Find from scratch %s with %s edges, the %s" % (what, best, optimum), "MATCHES %s" % best)
    return (
        "Search for %s with more than %s edges (the best published value)" % (what, best),
        "IMPROVES %s -> " % best,
    )


def degree_diameter(instance, best, calibration, optimum):
    d, k = instance.split("-")[1:]
    what = "maximum degree %s and diameter at most %s" % (d, k)
    if calibration:
        return (
            "Find from scratch a graph with %s on %s vertices, the %s" % (what, best, optimum),
            "MATCHES %s" % best,
        )
    return (
        "Search for a graph with %s on more than %s vertices (the largest published order)" % (what, best),
        "IMPROVES %s -> " % best,
    )


def autocorrelation(instance, best, calibration, optimum):
    n = instance.split("-")[1]
    if calibration:
        return (
            "Find from scratch a binary sequence of length %s with autocorrelation energy %s, the %s" % (n, best, optimum),
            "MATCHES %s" % best,
        )
    return (
        "Search for a binary sequence of length %s with autocorrelation energy below %s (the best published value)" % (n, best),
        "IMPROVES %s -> " % best,
    )


def covering_design(instance, best, calibration, optimum):
    v, k, t = instance.split("-")[1:]
    what = "a covering design C(%s,%s,%s)" % (v, k, t)
    if calibration:
        return ("Find from scratch %s in %s blocks, the %s" % (what, best, optimum), "MATCHES %s" % best)
    return (
        "Search for %s in fewer than %s blocks (the best published value)" % (what, best),
        "IMPROVES %s -> " % best,
    )


def schur(instance, best, calibration, optimum):
    variant, k = instance.split("-")
    rule = "x + y = z" if variant == "S" else "x + y = z with x and y different"
    if calibration:
        return (
            "Find from scratch a colouring of 1..%s with %s colours and no %s within a colour, the %s" % (best, k, rule, optimum),
            "MATCHES %s" % best,
        )
    return (
        "Search for a colouring of 1..n with %s colours and no %s within a colour, for n = %d or more (the best published colouring has n = %s)"
        % (k, rule, int(best) + 1, best),
        "IMPROVES %s -> " % best,
    )


PROBLEMS = [
    ("vdw-lower-bounds", "vdw", lambda i: i.split("-", 1)[1], vdw),
    ("sorting-networks", "sort", lambda i: i, sorting),
    ("covering-arrays", "ca", lambda i: i.split("-", 1)[1], covering),
    ("matmul-rank", "mm", lambda i: i, matmul),
    ("ramsey-witnesses", "ramsey", lambda i: i.split("-", 1)[1], ramsey),
    ("min-overlap", "overlap", lambda i: i, overlap),
    # Second wave (docs/problem-batch.md, "Second wave, proposed").
    ("snakes-and-coils", "cube", lambda i: i, snakes),
    ("degree-diameter", "dd", lambda i: i.split("-", 1)[1], degree_diameter),
    ("autocorrelation-sequences", "labs", lambda i: i.split("-", 1)[1], autocorrelation),
    ("covering-designs", "cd", lambda i: i.split("-", 1)[1], covering_design),
    ("schur-partitions", "schur", lambda i: i, schur),
]


# ---- Erdos problems (docs/erdos-problems.md): begin ----------------------------------------------
# A separate block, so that the problems above and their task files are unchanged. Each problem
# here is one Erdos problem; erdos_finish() adds to its tasks the rules of docs/erdos-problems.md.


def erdos_happy(instance, best, calibration, optimum):
    k = instance.split("-")[1]
    n = int(best) - 1
    if calibration:
        return (
            "Find from scratch %d points in the plane, no three on a line, with no %s of them in convex position (f(%s) = %s is the %s)"
            % (n, k, k, best, optimum),
            "MATCHES %s" % best,
        )
    return (
        "Search for %d points in the plane, no three on a line, with no %s of them in convex position (the largest published such set has %d points)"
        % (n + 1, k, n),
        "IMPROVES %s -> " % best,
    )


def erdos_schur(instance, best, calibration, optimum):
    k = instance.split("-")[1]
    if calibration:
        return (
            "Find from scratch a colouring of 1..%s with %s colours in which no colour holds x, y and x + y (S(%s) = %s is the %s)"
            % (best, k, k, best, optimum),
            "MATCHES %s" % best,
        )
    return (
        "Search for a colouring of 1..n with %s colours in which no colour holds x, y and x + y, for n = %d or more (the best published has n = %s)"
        % (k, int(best) + 1, best),
        "IMPROVES %s -> " % best,
    )


def erdos_property_b(instance, best, calibration, optimum):
    n = instance.split("-")[1]
    what = "%s-uniform hypergraph on at most 64 vertices that no two-colouring leaves with both colours in every edge" % n
    if calibration:
        return ("Find from scratch a %s, with %s edges (m(%s) = %s is the %s)" % (what, best, n, best, optimum), "MATCHES %s" % best)
    return (
        "Search for a %s, with fewer than %s edges (the best published has %s)" % (what, best, best),
        "IMPROVES %s -> " % best,
    )


def erdos_schutte(instance, best, calibration, optimum):
    k = instance.split("-")[1]
    what = "in which every %s vertices are all beaten by one other vertex" % k
    if calibration:
        return ("Find from scratch a tournament on %s vertices %s (f(%s) = %s is the %s)" % (best, what, k, best, optimum), "MATCHES %s" % best)
    return (
        "Search for a tournament on fewer than %s vertices %s (the smallest published has %s)" % (best, what, best),
        "IMPROVES %s -> " % best,
    )


def erdos_mols(instance, best, calibration, optimum):
    n = instance.split("-")[1]
    if calibration:
        return (
            "Find from scratch %s mutually orthogonal Latin squares of order %s (N(%s) = %s is the %s)" % (best, n, n, best, optimum),
            "MATCHES %s" % best,
        )
    return (
        "Search for %d mutually orthogonal Latin squares of order %s (the best published number is %s)" % (int(best) + 1, n, best),
        "IMPROVES %s -> " % best,
    )


ERDOS_PROBLEMS = [
    ("erdos-happy-ending", "erdos107", lambda i: i, erdos_happy),
    ("erdos-schur-numbers", "erdos483", lambda i: i, erdos_schur),
    ("erdos-property-b", "erdos901", lambda i: i, erdos_property_b),
    ("erdos-schutte-tournaments", "erdos902", lambda i: i, erdos_schutte),
    ("erdos-mols", "erdos724", lambda i: i, erdos_mols),
]
ERDOS_RULES = (
    " This instance belongs to an Erdos problem (docs/erdos-problems.md). Claim nothing beyond the line the checker printed: "
    "in NOTES.md and every other file, never write that an Erdos problem, a conjecture or a bound is solved, settled, disproved, improved or new, "
    "even when the checker prints IMPROVES; a person decides what a result means. "
    "Contact no one: post, comment, email, open an issue or submit nothing to erdosproblems.com, its forum, any database, wiki, author or journal."
)


def erdos_finish(problem, data):
    """Add the rules of docs/erdos-problems.md to a task of an Erdos problem; leave every other task as it is."""
    if problem not in {name for name, _, _, _ in ERDOS_PROBLEMS}:
        return data
    data["objective"] += ERDOS_RULES
    data["acceptanceCriteria"].append(
        "%sNOTES.md claims nothing about any Erdos problem beyond the checker's printed line, and nothing in the diff is a message to, or a submission for, anyone outside this repository"
        % data["output"]
    )
    data["resources"].append("docs/erdos-problems.md")
    return data


PROBLEMS += ERDOS_PROBLEMS
# ---- Erdos problems: end -------------------------------------------------------------------------


def read_record(problem):
    with open(os.path.join(ROOT, "problems", problem, "instances.tsv"), encoding="ascii") as handle:
        rows = [line.rstrip("\r\n").split("\t") for line in handle]
    return [row for row in rows[1:] if row and row[0]]


def task(problem, slug, instance, kind, status, best, describe):
    calibration = kind == "calibration"
    optimum = "reported optimum" if status == "reported-exact" else "known optimum"
    goal, word = describe(instance, best, calibration, optimum)
    folder = "problems/%s/work/%s/" % (problem, instance)
    result = folder + "results/%s.txt" % instance
    notes = folder + "NOTES.md"
    aside = " (the instance's own name, `record`, aside)" if instance == "record" else ""
    command = "python -I -B problems/%s/check.py %s" % (problem, result)
    known = {
        "exact": "the answer is known",
        "reported-exact": "the answer is reported in a source that is not yet verified (see instances.tsv)",
        "published": "the value is a published one that better values have since replaced",
    }.get(status)
    if calibration:
        purpose = (
            "This is a CALIBRATION task: %s. Its purpose is to show that a search method works before it is pointed at an open instance; reaching that value is the whole goal, and it is not a new result."
            % known
        )
        how = "a line beginning" if word.startswith("REACHES") else "exactly"
        met = "`%s` exits 0 and prints %s `PASS %s %s %s`" % (command, how, problem, instance, word)
    else:
        purpose = "This is an OPEN instance: the value to beat is the best published one in problems/%s/instances.tsv. Failing to improve on it is an acceptable outcome, as long as it is reported honestly." % problem
        met = "`%s` exits 0 and prints a line beginning `PASS %s %s %s`" % (command, problem, instance, word)
    return {
        "project": "atltuae",
        "lane": "donated",
        "urgent": False,
        "status": "open",
        "requestor": "TO BE SECURED",
        "verifiedNeed": False,
        "id": PREFIX + slug + "-" + instance_slug(problem, instance),
        "title": ("Calibration: " if calibration else "Open: ") + goal.split(" (")[0].split(". ")[0],
        "type": "research",
        "priority": "high" if calibration else "medium",
        "domain": ["hard-problems", "mathematics", "verification"],
        "riskTier": "medium",
        "deliverable": "pr",
        "tokenEstimate": "medium" if calibration else "large",
        "context": (
            "One instance of a batch problem (docs/problem-batch.md), worked by an unattended agent in the platform's sandbox with Python 3 (standard library only) and git, %s per launch. "
            "Do not use the network or install any package, even where a host answers. "
            "Do not run the repository's JavaScript checks (pnpm lint, build or test) and do not install Node for them: this task changes no JavaScript, and CI runs them. "
            "Do not run problems/verify_all.py: it has to ask the GitHub remote, which the sandbox cannot reach; CI and a person run it. "
            "The problem record is problems/%s/PROBLEM.md; the checker problems/%s/check.py is the only judge, and a person re-runs it from the default branch before anything counts. %s "
            "This task waits for no other task and writes only inside %s, so it cannot collide with any other task."
            % (LAUNCH if calibration else OPEN_LAUNCH, problem, problem, purpose, folder)
        ),
        "objective": (
            "%s. Write the certificate to %s in the format of PROBLEM.md and run `%s` on it. "
            "Commit every passing result at once, before searching further, so that a launch cut off at any moment keeps it. %s"
            "Keep %sNOTES.md current: first the resume point (the checkpoint in %sstate/ and the exact command that continues), then what was tried, for how long, and what it gave. "
            "Write into NOTES.md what the acceptance criteria ask for: a reviewer sees only the files in the diff. "
            "Never edit a problem record, a checker, its tests, examples or instances.tsv, and never touch another instance's folder. Send nothing outside this repository."
            % (goal, result, command, "" if calibration else OPEN_METHOD, folder, folder)
        ),
        "acceptanceCriteria": [
            met + "; %s carries that line exactly as printed" % notes,
            "`python -I -B problems/%s/test_check.py` passes, and %s gives that command and its result" % (problem, notes),
            "The diff changes nothing outside %s; search code is in %ssearch/ (standard library only), checkpoints in %sstate/ under 5 MB each, nothing else is in the folder, and no other path there contains `result`" % (folder, folder, folder),
            "%s opens with a current resume point and lists every approach tried, how long it ran and what it gave%s" % (
                notes,
                "" if calibration else "; when the first criterion is not met, at least three of them differ in kind, or it says why fewer were worth trying",
            ),
            "%s and the other files in the diff call no result new, a record or solved%s" % (notes, aside),
            "%s states that the work was AI-assisted and is not to be merged until a person has run problems/verify_all.py from the default branch" % notes,
            "If the first criterion is not met, %s says so plainly and gives the checker line of any weaker valid result kept in the folder; a VALID-BELOW line (exit 3) is not a pass, and this task is then not done" % notes,
        ],
        "resources": [
            "docs/problem-batch.md",
            "problems/%s/PROBLEM.md" % problem,
            "problems/%s/check.py" % problem,
            "problems/%s/instances.tsv" % problem,
        ],
        "output": folder,
        "outputLicense": "MIT",
        "provenance": "generated",
    }


def instance_slug(problem, instance):
    for name, _, slug, _ in PROBLEMS:
        if name == problem:
            return slug(instance).lower()
    raise KeyError(problem)


def generate():
    files = {}
    for problem, slug, _, describe in PROBLEMS:
        for instance, kind, status, best, _ in read_record(problem):
            shipped = os.path.exists(os.path.join(ROOT, "problems", problem, "examples", "good", instance + ".txt"))
            if shipped != (kind == "example"):
                raise SystemExit(
                    "refused: %s %s is a row of kind %s and %s in examples/good/"
                    % (problem, instance, kind, "has a file" if shipped else "has no file")
                )
            if kind == "example":
                continue
            data = erdos_finish(problem, task(problem, slug, instance, kind, status, best, describe))
            files[data["id"] + ".json"] = json.dumps(data, indent=2, ensure_ascii=True) + "\n"
    return files


def on_disk():
    found = {}
    for name in sorted(os.listdir(TASKS)):
        if name.startswith(PREFIX) and name.endswith(".json"):
            with open(os.path.join(TASKS, name), encoding="utf-8", newline="") as handle:
                found[name] = handle.read().replace("\r\n", "\n")
    return found


def main(argv):
    wanted = generate()
    found = on_disk()
    left = {name for name, text in found.items() if name in IN_REVIEW or json.loads(text)["status"] != "open"}
    wanted = {name: text for name, text in wanted.items() if name not in left}
    found = {name: text for name, text in found.items() if name not in left}
    if argv[1:] == ["--write"]:
        for name in found:
            if name not in wanted:
                os.remove(os.path.join(TASKS, name))
        for name, text in wanted.items():
            with open(os.path.join(TASKS, name), "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
        print("wrote %d task files, left %d alone" % (len(wanted), len(left)))
        return 0
    if argv[1:] == ["--check"]:
        same = found == wanted
        print("task files match the generator" if same else "task files differ from the generator: run --write")
        return 0 if same else 1
    print(__doc__.strip().split("\n\n")[1])
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
