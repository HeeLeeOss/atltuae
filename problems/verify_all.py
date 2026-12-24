"""Judge a result branch with the default branch's checkers, without running anything from it.

Run this file from a clean checkout of the DEFAULT branch. Never run the copy in
a result branch, and never run anything else from a result branch.

    python -I -B problems/verify_all.py --self-test
        Runs each checker's own tests, by naming each test file (no discovery).

    python -I -B problems/verify_all.py <result-branch-checkout> [--allow-none] [--timeout S]
        Finds the result files in the other checkout, copies only those whose
        path is exactly problems/<id>/work/<instance>/results/<instance>.txt,
        with <id> and <instance> named in this checkout's records, into a fresh
        temporary folder, and judges each with this checkout's check.py in its
        own `python -I -B` process, by absolute path, from an empty working
        folder. Nothing from the other checkout is imported or executed; its
        files are only read as bytes.

    python -I -B problems/verify_all.py --files <file> [<file> ...] [--timeout S]
        The same for named files; each path must end in
        problems/<id>/work/<instance>/results/<instance>.txt.

Any other file whose path mentions "result", any link, and any result file in
the wrong place is UNEXPECTED and fails the run. A checker that runs past the
timeout is NOT JUDGED. Checker output is shown with every byte outside
printable ASCII escaped. The exit code is 0 only when at least one result was
judged (unless --allow-none), every result passed, and nothing was unexpected.
Standard library only.
"""

import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
MAX_BYTES = 8 * 1024 * 1024
DEFAULT_TIMEOUT = 300.0


def safe(text):
    """Escape everything outside printable ASCII, so no output can move the cursor or hide text."""
    if isinstance(text, bytes):
        text = text.decode("latin-1")
    return "".join(ch if " " <= ch <= "~" else "\\x%02x" % (ord(ch) & 0xFF) for ch in text)


def problems():
    """Problem id -> set of instance names, from this checkout's records."""
    found = {}
    for name in sorted(os.listdir(ROOT)):
        folder = os.path.join(ROOT, name)
        record = os.path.join(folder, "instances.tsv")
        if not (os.path.isfile(os.path.join(folder, "check.py")) and os.path.isfile(record)):
            continue
        with open(record, encoding="ascii") as handle:
            rows = [line.rstrip("\r\n").split("\t") for line in handle][1:]
        found[name] = {row[0] for row in rows if row and row[0]}
    return found


def expected_result(parts, known):
    """(id, instance) when `parts` is exactly <id>/work/<instance>/results/<instance>.txt."""
    if len(parts) != 5:
        return None
    problem, work, instance, results, filename = parts
    if work != "work" or results != "results" or filename != instance + ".txt":
        return None
    if problem not in known or instance not in known[problem]:
        return None
    return problem, instance


def collect_from_checkout(checkout, known, unexpected):
    base = os.path.join(checkout, "problems")
    collected = []
    if not os.path.isdir(base):
        return collected
    for where, dirs, files in os.walk(base, followlinks=False):
        for name in list(dirs):
            path = os.path.join(where, name)
            if os.path.islink(path):
                unexpected.append(os.path.relpath(path, base))
                dirs.remove(name)
        for name in files:
            path = os.path.join(where, name)
            rel = os.path.relpath(path, base)
            parts = rel.replace("\\", "/").split("/")
            if not any("result" in part.lower() for part in parts):
                continue
            hit = expected_result(parts, known)
            if hit is None or os.path.islink(path):
                unexpected.append(rel)
            else:
                collected.append((hit[0], hit[1], path))
    return sorted(collected)


def collect_from_files(paths, known, unexpected):
    collected = []
    for path in paths:
        parts = os.path.abspath(path).replace("\\", "/").split("/")
        hit = expected_result(parts[-5:], known) if len(parts) >= 6 and parts[-6] == "problems" else None
        if hit is None or os.path.islink(path) or not os.path.isfile(path):
            unexpected.append(path)
        else:
            collected.append((hit[0], hit[1], path))
    return sorted(collected)


def judge(collected, timeout):
    """Copy each result into a fresh folder and run this checkout's checker on the copy."""
    counts = {"PASS": 0, "FAIL": 0, "ERROR": 0, "NOT JUDGED": 0}
    kinds = {"IMPROVES": 0, "MATCHES": 0, "VALID-BELOW": 0}
    with tempfile.TemporaryDirectory() as scratch:
        neutral = os.path.join(scratch, "cwd")
        os.mkdir(neutral)
        for number, (problem, instance, path) in enumerate(collected):
            label = "%s %s" % (problem, instance)
            with open(path, "rb") as handle:
                data = handle.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                print("NOT JUDGED %s: larger than 8 MiB" % label)
                counts["NOT JUDGED"] += 1
                continue
            folder = os.path.join(scratch, "r%d" % number)
            os.mkdir(folder)
            copy = os.path.join(folder, instance + ".txt")
            with open(copy, "wb") as handle:
                handle.write(data)
            check = os.path.join(ROOT, problem, "check.py")
            try:
                done = subprocess.run(
                    [sys.executable, "-I", "-B", check, copy],
                    cwd=neutral,
                    capture_output=True,
                    timeout=timeout,
                )
            except subprocess.TimeoutExpired:
                print("NOT JUDGED %s: the checker ran past %g seconds" % (label, timeout))
                counts["NOT JUDGED"] += 1
                continue
            line = safe(done.stdout.strip()) or "(no output)"
            word = line.split(" ", 1)[0]
            if done.returncode == 0 and word == "PASS":
                counts["PASS"] += 1
                for kind in kinds:
                    if (" %s " % kind) in line:
                        kinds[kind] += 1
            elif done.returncode == 1:
                counts["FAIL"] += 1
            else:
                counts["ERROR"] += 1
            print("%s: %s (exit %d)" % (label, line, done.returncode))
    return counts, kinds


def self_test(timeout):
    failures = 0
    with tempfile.TemporaryDirectory() as neutral:
        for problem in problems():
            test = os.path.join(ROOT, problem, "test_check.py")
            try:
                done = subprocess.run(
                    [sys.executable, "-I", "-B", test], cwd=neutral, capture_output=True, timeout=timeout
                )
                status = "ok" if done.returncode == 0 else "FAILED"
            except subprocess.TimeoutExpired:
                status = "NOT RUN (timeout)"
            failures += status != "ok"
            print("%s checker tests %s" % (problem, status))
    print("self-test: %s" % ("all passed" if failures == 0 else "%d failed" % failures))
    return 0 if failures == 0 else 1


def main(argv):
    args = list(argv[1:])
    timeout = DEFAULT_TIMEOUT
    allow_none = False
    if "--timeout" in args:
        at = args.index("--timeout")
        timeout = float(args[at + 1])
        del args[at : at + 2]
    if "--allow-none" in args:
        args.remove("--allow-none")
        allow_none = True
    if args == ["--self-test"]:
        return self_test(max(timeout, 600.0))
    known = problems()
    unexpected = []
    if args and args[0] == "--files" and len(args) > 1:
        collected = collect_from_files(args[1:], known, unexpected)
    elif len(args) == 1 and os.path.isdir(args[0]):
        checkout = os.path.realpath(args[0])
        here = os.path.realpath(ROOT)
        if here == checkout or here.startswith(checkout + os.sep):
            print("REFUSED: run this file from a different checkout (the default branch's), not from the one judged")
            return 2
        collected = collect_from_checkout(checkout, known, unexpected)
    else:
        print(__doc__.strip().split("\n\n")[1])
        return 2
    for path in unexpected:
        print("UNEXPECTED %s: not judged; only problems/<id>/work/<instance>/results/<instance>.txt is" % safe(path))
    counts, kinds = judge(collected, timeout)
    judged = len(collected) - counts["NOT JUDGED"]
    print(
        "judged %d of %d: %d PASS (%d IMPROVES, %d MATCHES, %d VALID-BELOW), %d FAIL, %d ERROR, %d NOT JUDGED, %d UNEXPECTED"
        % (
            judged,
            len(collected),
            counts["PASS"],
            kinds["IMPROVES"],
            kinds["MATCHES"],
            kinds["VALID-BELOW"],
            counts["FAIL"],
            counts["ERROR"],
            counts["NOT JUDGED"],
            len(unexpected),
        )
    )
    if unexpected or counts["FAIL"] or counts["ERROR"] or counts["NOT JUDGED"]:
        return 1
    if not collected and not allow_none:
        print("nothing was judged")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
