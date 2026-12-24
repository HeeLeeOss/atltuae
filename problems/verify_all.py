"""Judge a result branch with the default branch's checkers, without running anything from it.

Run this file from a checkout of the DEFAULT branch. Never run the copy in a
result branch, and never run anything else from a result branch.

    python -I -B problems/verify_all.py --self-test
        Runs each checker's own tests, by naming each test file (no discovery).

    python -I -B problems/verify_all.py <result-branch-checkout> [--timeout S]
        Judges every result file in the other checkout.

    python -I -B problems/verify_all.py --files <file> [<file> ...] [--timeout S]
        Judges the named files; each path must end in
        problems/<id>/work/<instance>/results/<instance>.txt.

    python -I -B problems/verify_all.py <result-branch-checkout> --pull-request [--timeout S]
        For CI: judges the result files that the checkout's HEAD changes since
        it left origin/main. Fails when files under problems/<id>/work/ are
        changed together with any other path. A pull request that changes no
        work file is reported as not a results pull request.

It prints first which checkout and commit supply the checkers and records, and
which supply the results. It refuses (exit 2) unless every file of its own
problems/ folder, apart from <id>/work/, is identical to origin/main's: the
bytes on disk are hashed and compared with git's tree, so neither a local edit
nor a commit on another branch can change a checker or a value to beat. It
refuses to judge its own checkout. Run `git fetch origin` before it.

Only files whose path is exactly problems/<id>/work/<instance>/results/<instance>.txt,
with <id> and <instance> named in this checkout's records, are judged. Each is
copied into a fresh temporary folder and judged by this checkout's check.py in
its own `python -I -B` process, by absolute path, from an empty working folder.
Nothing from the other checkout is imported or executed; its files are only
read as bytes. Under work/<instance>/ only NOTES.md, search/, state/ and that
result file belong; anything else there, any result-like file elsewhere under
problems/, and any link is UNEXPECTED and fails the run. A checker that runs
past the timeout is NOT JUDGED. Every byte outside printable ASCII is escaped.

Exit 0: at least one result was judged and all passed (with --pull-request,
also when there was no result to judge, which is said). Exit 3: nothing worse
than VALID-BELOW, which is not a pass. Exit 1: anything else. Exit 2: refused.
Standard library and git only.
"""

import hashlib
import os
import stat
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
MAX_BYTES = 8 * 1024 * 1024
DEFAULT_TIMEOUT = 300.0
MAIN = "refs/remotes/origin/main"


class Refused(Exception):
    """Judging would not be trustworthy (exit 2)."""


def safe(text):
    """Escape everything outside printable ASCII, so no output can move the cursor or hide text."""
    if isinstance(text, bytes):
        text = text.decode("latin-1")
    return "".join(ch if " " <= ch <= "~" else ascii(ch)[1:-1] for ch in text)


def is_link(path):
    """True for a symbolic link, and on Windows for a junction or any other reparse point."""
    try:
        info = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)


def git(where, *args):
    """git's stdout as bytes, or None when git is missing or fails."""
    names = ("git.exe",) if os.name == "nt" else ("git",)
    program = None
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        if program is None and os.path.isabs(folder):  # never the current folder
            program = next((p for p in (os.path.join(folder, n) for n in names) if os.path.isfile(p)), None)
    if program is None:
        return None
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    command = [program, "--no-replace-objects", "-c", "core.fsmonitor=false", "-c", "safe.bareRepository=explicit"]
    try:
        done = subprocess.run(command + ["-C", where] + list(args), capture_output=True, env=env, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def commit_of(where, name="HEAD"):
    out = git(where, "rev-parse", "--verify", "--quiet", name + "^{commit}")
    return out.decode("ascii", "replace").strip() if out else None


def described(where):
    commit = commit_of(where)
    return "%s at %s" % (safe(where), "commit " + commit if commit else "no commit (not a git checkout)")


def is_work(parts):
    """True for a path under problems/ that is inside <id>/work/."""
    return len(parts) > 2 and parts[1] == "work"


def require_default_branch():
    """Refuse unless this problems/ folder is origin/main's; return that commit."""
    commit = commit_of(ROOT, MAIN)
    if commit is None:
        raise Refused("cannot tell whether these checkers are origin/main's: no git, or no origin/main here")
    top = git(ROOT, "rev-parse", "--show-toplevel")
    if top is None or os.path.normcase(os.path.realpath(top.decode("utf-8", "replace").strip())) != os.path.normcase(
        os.path.realpath(os.path.dirname(ROOT))
    ):
        raise Refused("this file is not in the problems/ folder at the top of a git checkout")
    listing = git(os.path.dirname(ROOT), "ls-tree", "-r", "-z", commit, "problems/")
    if not listing:
        raise Refused("origin/main at commit %s has no problems/ folder" % commit)
    wanted = {}
    for entry in listing.split(b"\0"):
        if entry:
            about, _, path = entry.partition(b"\t")
            mode, _, name = about.decode("ascii").split(" ")
            parts = path.decode("utf-8", "surrogateescape").split("/")[1:]
            if not is_work(parts):
                wanted["/".join(parts)] = name if mode.startswith("100") else "not a plain file"
    different = set(wanted)
    for where, dirs, files in os.walk(ROOT, followlinks=False):
        base = [] if where == ROOT else os.path.relpath(where, ROOT).replace("\\", "/").split("/")
        for name in list(dirs):
            if is_link(os.path.join(where, name)):
                different.add("/".join(base + [name]))
                dirs.remove(name)
            elif name == "__pycache__" or (len(base) == 1 and name == "work"):
                dirs.remove(name)
        for name in files:
            rel = "/".join(base + [name])
            path = os.path.join(where, name)
            if rel in wanted and not is_link(path):
                with open(path, "rb") as handle:
                    data = handle.read()
                # A Windows checkout may hold CRLF where git holds LF.
                if wanted[rel] in (blob(data, wanted[rel]), blob(data.replace(b"\r\n", b"\n"), wanted[rel])):
                    different.discard(rel)
            else:
                different.add(rel)
    if different:
        shown = ", ".join("problems/" + safe(name) for name in sorted(different)[:5])
        raise Refused(
            "%d file(s) of this checkout's problems/ differ from origin/main at commit %s: %s. "
            "Judge from a clean checkout of the default branch" % (len(different), commit, shown)
        )
    return commit


def blob(data, like):
    """git's object name for a file's bytes, in the hash the repository uses."""
    make = hashlib.sha256 if len(like) == 64 else hashlib.sha1
    return make(b"blob %d\0" % len(data) + data).hexdigest()


def problems():
    """Problem id -> the instances a task may work, from this checkout's records (not `example` rows)."""
    found = {}
    for name in sorted(os.listdir(ROOT)):
        folder = os.path.join(ROOT, name)
        record = os.path.join(folder, "instances.tsv")
        if not (os.path.isfile(os.path.join(folder, "check.py")) and os.path.isfile(record)):
            continue
        with open(record, encoding="ascii") as handle:
            rows = [line.rstrip("\r\n").split("\t") for line in handle][1:]
        found[name] = {row[0] for row in rows if len(row) > 1 and row[1] != "example"}
    return found


def classify(parts, known):
    """What a path under problems/ is: "result", "work", "unexpected" or "other" (not a result matter)."""
    low = [part.lower() for part in parts]
    result_like = any("result" in part for part in low)
    if len(parts) > 3 and parts[1] == "work" and parts[2] in known.get(parts[0], ()):
        if parts[3:] == ["results", parts[2] + ".txt"]:
            return "result"
        notes = parts[3:] == ["NOTES.md"]
        inside = len(parts) > 4 and parts[3] in ("search", "state")
        return "work" if (notes or inside) and not result_like else "unexpected"
    if "work" in low or result_like:
        return "unexpected"
    names = {instance.lower() + ".txt" for instances in known.values() for instance in instances}
    if low[-1] in names and "examples" not in parts:
        return "unexpected"
    return "other"


def has_link(top, parts):
    path = top
    for part in parts:
        path = os.path.join(path, part)
        if is_link(path):
            return True
    return False


def collect_from_checkout(checkout, known, unexpected):
    base = os.path.join(checkout, "problems")
    if is_link(base):
        raise Refused("the result checkout's problems/ is a link")
    collected = []
    for where, dirs, files in os.walk(base, followlinks=False):
        for name in list(dirs):
            path = os.path.join(where, name)
            if is_link(path):
                unexpected.append(os.path.relpath(path, checkout))
                dirs.remove(name)
        for name in files:
            path = os.path.join(where, name)
            parts = os.path.relpath(path, base).replace("\\", "/").split("/")
            kind = classify(parts, known)
            if kind == "unexpected" or is_link(path):
                unexpected.append(os.path.relpath(path, checkout))
            elif kind == "result":
                collected.append((parts[0], parts[2], path))
    return sorted(collected)


def collect_from_files(paths, known, unexpected):
    collected = []
    for path in paths:
        parts = path.replace("\\", "/").split("/")
        top = os.path.dirname(path)
        for _ in range(5):
            top = os.path.dirname(top)
        good = len(parts) > 6 and parts[-6] == "problems" and classify(parts[-5:], known) == "result"
        if not good or has_link(top, parts[-6:]) or not os.path.isfile(path):
            unexpected.append(path)
        else:
            collected.append((parts[-5], parts[-3], path))
    return sorted(set(collected))


def collect_from_pull_request(checkout, known, unexpected):
    """The changed result files, or None (after saying why) when the run ends without judging any."""
    if is_link(os.path.join(checkout, "problems")):
        raise Refused("the result checkout's problems/ is a link")
    base = commit_of(checkout, MAIN)
    out = base and git(checkout, "diff", "--name-only", "--no-renames", "--no-ext-diff", "-z", base + "...HEAD")
    if out is None:
        raise Refused("cannot list what the pull request changes (needs git, origin/main and their shared history)")
    changed = [name.decode("utf-8", "surrogateescape") for name in out.split(b"\0") if name]
    print("the pull request changes %d file(s) since it left origin/main at commit %s" % (len(changed), base))
    collected, work, other = [], [], []
    for name in changed:
        parts = name.split("/")
        kind = classify(parts[1:], known) if len(parts) > 1 and parts[0].lower() == "problems" else "other"
        path = os.path.join(checkout, *parts)
        if kind == "other":
            other.append(name)
            continue
        work.append(name)
        if kind == "unexpected" or parts[0] != "problems" or has_link(checkout, parts):
            unexpected.append(name)
        elif kind == "result":
            if os.path.isfile(path):
                collected.append((parts[1], parts[3], path))
            else:
                unexpected.append(name + " (deleted)")
    if work and other:
        print("FAILED: a results pull request may change only problems/<id>/work/<instance>/, but this one also changes:")
        for name in other:
            print("  " + safe(name))
        return 1, []
    if not work:
        print("not a results pull request: it changes nothing under problems/<id>/work/. It changes:")
        for name in other:
            print("  " + safe(name))
        print("NOTHING WAS JUDGED, and the changed files themselves were not tested here: a person reviews them")
        return 0, []
    if not collected and not unexpected:
        print("NOTHING WAS JUDGED: the pull request changes notes, search code or state, and no result file")
        return 0, []
    return None, sorted(collected)


def judge(collected, timeout):
    """Copy each result into a fresh folder and run this checkout's checker on the copy."""
    counts = dict.fromkeys(("PASS", "VALID-BELOW", "FAIL", "ERROR", "NOT JUDGED"), 0)
    kinds = dict.fromkeys(("IMPROVES", "MATCHES", "REACHES"), 0)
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
                    [sys.executable, "-I", "-B", check, copy], cwd=neutral, capture_output=True, timeout=timeout
                )
            except subprocess.TimeoutExpired:
                print("NOT JUDGED %s: the checker ran past %g seconds" % (label, timeout))
                counts["NOT JUDGED"] += 1
                continue
            line = safe(done.stdout.strip()) or "(no output)"
            kind = next((k for k in kinds if line.startswith("PASS %s %s " % (label, k))), None)
            if done.returncode == 0 and kind:
                counts["PASS"] += 1
                kinds[kind] += 1
            elif done.returncode == 3 and line.startswith("VALID-BELOW %s " % label):
                counts["VALID-BELOW"] += 1
            elif done.returncode == 1 and line.startswith("FAIL "):
                counts["FAIL"] += 1
            else:
                counts["ERROR"] += 1
            print("%s: %s (exit %d)" % (label, line, done.returncode))
    return counts, kinds


def self_test(timeout):
    failures = 0
    print("self-test of the checkers from: %s (nothing is judged)" % described(os.path.dirname(ROOT)))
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


def refuse_own_checkout(own, other):
    a, b = (os.path.normcase(os.path.realpath(path)) for path in (own, other))
    if a == b or a.startswith(b.rstrip(os.sep) + os.sep) or b.startswith(a.rstrip(os.sep) + os.sep):
        raise Refused("the results are in the checkout this file runs from; check the branch out in a separate folder")


def main(argv):
    args = list(argv[1:])
    timeout = DEFAULT_TIMEOUT
    if "--timeout" in args[:-1]:
        at = args.index("--timeout")
        timeout = float(args[at + 1])
        del args[at : at + 2]
    pull_request = "--pull-request" in args
    if pull_request:
        args.remove("--pull-request")
    if args == ["--self-test"] and not pull_request:
        return self_test(max(timeout, 600.0))
    files = [os.path.abspath(path) for path in args[1:]] if args[:1] == ["--files"] and not pull_request else []
    if not files and not (len(args) == 1 and os.path.isdir(args[0])):
        print("\n\n".join(__doc__.strip().split("\n\n")[1:6]))
        return 2
    own = os.path.dirname(ROOT)
    print("checkers and records from: %s" % described(own))
    unexpected = []
    status = None
    try:
        if files:
            for folder in sorted({os.path.dirname(path) for path in files}):
                print("results from: %s" % described(folder))
        else:
            checkout = os.path.realpath(args[0])
            print("results from: %s" % described(checkout))
        for path in files or [checkout]:
            refuse_own_checkout(own, path)
        print("problems/ here (apart from work/) is identical to origin/main at commit %s" % require_default_branch())
        known = problems()
        if files:
            collected = collect_from_files(files, known, unexpected)
        elif pull_request:
            status, collected = collect_from_pull_request(checkout, known, unexpected)
        else:
            collected = collect_from_checkout(checkout, known, unexpected)
    except Refused as reason:
        print("REFUSED: %s. Nothing was judged" % reason)
        return 2
    for path in unexpected:
        print("UNEXPECTED %s: not judged; see the allowed paths in problems/verify_all.py" % safe(path))
    if status is not None:
        return status
    counts, kinds = judge(collected, timeout)
    print(
        "judged %d of %d: %d PASS (%d IMPROVES, %d MATCHES, %d REACHES), %d VALID-BELOW, %d FAIL, %d ERROR, "
        "%d NOT JUDGED, %d UNEXPECTED"
        % (
            len(collected) - counts["NOT JUDGED"],
            len(collected),
            counts["PASS"],
            kinds["IMPROVES"],
            kinds["MATCHES"],
            kinds["REACHES"],
            counts["VALID-BELOW"],
            counts["FAIL"],
            counts["ERROR"],
            counts["NOT JUDGED"],
            len(unexpected),
        )
    )
    if not collected:
        print("nothing was judged")
        return 1
    if unexpected or counts["FAIL"] or counts["ERROR"] or counts["NOT JUDGED"]:
        return 1
    if counts["VALID-BELOW"]:
        print("VALID-BELOW is not a pass: the file is valid but does not reach the recorded value")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
