"""Judge a pull request's results with the default branch's checkers, reading them from git.

Run this file from an up-to-date, clean checkout of the DEFAULT branch. Never
run the copy in a pull request, and never run anything else from one.

    python -I -B problems/verify_all.py --pull-request <n> --expect <full commit> [--timeout S]
        Judges the result files that pull request <n> changes since it left
        the default branch. --expect is its head commit in full, as its page
        shows it. The remote is asked now for the head of pull request <n>;
        any other commit, a shortened one or an unknown number is refused.
        Fetch it first: git fetch origin pull/<n>/head.

    python -I -B problems/verify_all.py <commit or ref> --expect <full commit> [--timeout S]
        The same for a fetched commit or ref, such as FETCH_HEAD, without
        checking which pull request it belongs to. A mismatch is refused.

    python -I -B problems/verify_all.py --self-test
        Runs each checker's own tests, by naming each test file (no discovery).

The results are read from git's objects for that one commit, never from files
in any folder, so an uncommitted file or a folder left from another pull
request cannot be judged. The commit, and the pull request when a number was
given, are named on the first and the last line.

It asks the remote `origin` now which commit its default branch is at, and
refuses (exit 2) when it cannot ask, when this checkout is not at exactly that
commit, when the checkout is not clean, or when the bytes of any file of
problems/ outside <id>/work/ differ from that commit's. The local name
origin/main is not used, since it can be stale or rewritten.

Only paths that are exactly problems/<id>/work/<instance>/results/<instance>.txt,
with <id> and <instance> named in this checkout's records, are judged. Each is
written into a fresh temporary folder and judged by this checkout's check.py in
its own `python -I -B` process, by absolute path, from an empty working folder.
Nothing from the commit is checked out, imported or executed. Under
work/<instance>/ only NOTES.md, search/, state/ and that result file belong;
anything else there, any result-like file elsewhere under problems/, any link
and any deleted result is UNEXPECTED and fails the run. So does changing any
other path together with files under work/. A checker that runs past the
timeout is NOT JUDGED. Every byte outside printable ASCII is escaped.

Exit 0: every changed result passed, or there was none, which is said. Exit 3:
nothing worse than VALID-BELOW, which is not a pass. Exit 1: anything else.
Exit 2: refused. Standard library and git only.
"""

import hashlib
import os
import re
import stat
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
MAX_BYTES = 8 * 1024 * 1024
DEFAULT_TIMEOUT = 300.0
COMMIT = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")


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
    env["GIT_TERMINAL_PROMPT"] = "0"
    command = [program, "--no-replace-objects", "-c", "core.fsmonitor=false", "-c", "safe.bareRepository=explicit"]
    try:
        done = subprocess.run(command + ["-C", where] + list(args), capture_output=True, env=env, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def commit_of(where, name="HEAD"):
    out = git(where, "rev-parse", "--verify", "--quiet", name + "^{commit}")
    return out.decode("ascii", "replace").strip() if out else None


def text(raw):
    return raw.decode("utf-8", "surrogateescape").strip()


def remote_default_branch(top):
    """(branch name, commit) of origin's default branch, asked of the remote now."""
    url = git(top, "remote", "get-url", "origin")
    if url is None:
        raise Refused("no git, not a git checkout, or no remote named origin")
    shown = safe(re.sub(r"//[^/@]*@", "//", text(url)))
    branch = commit = None
    for line in text(git(top, "ls-remote", "--symref", "origin", "HEAD") or b"").split("\n"):
        value, _, name = line.partition("\t")
        if name == "HEAD" and value.startswith("ref: refs/heads/"):
            branch = safe(value[len("ref: refs/heads/") :])
        elif name == "HEAD" and COMMIT.fullmatch(value):
            commit = value
    if not branch or not commit:
        raise Refused("cannot ask the remote %s where its default branch is; offline is not a pass" % shown)
    return branch, commit, shown


def remote_pull_request(top, number):
    """The head commit of a pull request, asked of the remote now."""
    ref = "refs/pull/%s/head" % number
    out = git(top, "ls-remote", "origin", ref)
    if out is None:
        raise Refused("cannot ask the remote for pull request %s; offline is not a pass" % number)
    for line in text(out).split("\n"):
        value, _, name = line.partition("\t")
        if name == ref and COMMIT.fullmatch(value):
            return value
    raise Refused("the remote has no pull request %s" % number)


def is_work(parts):
    """True for a path under problems/ that is inside <id>/work/."""
    return len(parts) > 2 and parts[1] == "work"


def same_path(a, b):
    a, b = (os.path.normcase(os.path.realpath(path)) for path in (a, b))
    return a == b


def require_default_branch():
    """Refuse unless this checkout is the remote's default branch as it is now; return its commit."""
    top = os.path.dirname(ROOT)
    branch, commit, url = remote_default_branch(top)
    here = commit_of(top)
    if here != commit:
        raise Refused(
            "this checkout is at commit %s, but the remote's %s is at commit %s (%s). Update it" % (here, branch, commit, url)
        )
    shown = git(top, "rev-parse", "--show-toplevel")
    if shown is None or not same_path(text(shown), top):
        raise Refused("this file is not in the problems/ folder at the top of a git checkout")
    status = git(top, "status", "--porcelain", "--untracked-files=all")
    if status is None or status.strip():
        raise Refused("this checkout is not clean (see git status)")
    listing = git(top, "ls-tree", "-r", "-z", commit, "problems/")
    if not listing:
        raise Refused("the default branch at commit %s has no problems/ folder" % commit)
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
            "%d file(s) of this checkout's problems/ differ from commit %s: %s" % (len(different), commit, shown)
        )
    print("checkers and records from: %s, commit %s" % (safe(top), commit))
    print("  which is the remote's %s, asked now: %s" % (branch, url))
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


def collect(base, commit, judged, known, unexpected):
    """(problem, instance, object) of each result file the commit changes since it left `base`.

    Returns (exit code, []) after saying why when the run ends without judging any.
    """
    top = os.path.dirname(ROOT)
    start = git(top, "merge-base", base, commit)
    out = start and git(top, "diff-tree", "-r", "-z", "--raw", "--no-abbrev", "--no-renames", text(start), commit)
    if out is None:
        raise Refused("commit %s and the default branch share no history here (is this a shallow clone?)" % commit)
    fields = out.split(b"\0")
    changed = [(fields[i].decode("ascii").split(" "), fields[i + 1]) for i in range(0, len(fields) - 1, 2)]
    if not changed:
        raise Refused("commit %s changes nothing that the default branch does not have" % commit)
    print("it changes %d file(s) since it left the default branch at commit %s" % (len(changed), text(start)))
    collected, work, other = [], [], []
    for (_, mode, _, name, _), raw in changed:
        path = raw.decode("utf-8", "surrogateescape")
        parts = path.split("/")
        kind = classify(parts[1:], known) if len(parts) > 1 and parts[0].lower() == "problems" else "other"
        if kind == "other":
            other.append(path)
            continue
        work.append(path)
        if kind == "result" and mode == "000000":
            unexpected.append(path + " (deleted)")
        elif kind == "unexpected" or parts[0] != "problems" or mode not in ("100644", "100755", "000000"):
            unexpected.append(path)
        elif kind == "result":
            collected.append((parts[1], parts[3], name))
    if work and other:
        print("FAILED: a results pull request may change only problems/<id>/work/<instance>/, but this one also changes:")
        for path in other:
            print("  " + safe(path))
        print("%s: NOTHING WAS JUDGED" % judged)
        return 1, []
    if not work:
        print("not a results pull request: it changes nothing under problems/<id>/work/. It changes:")
        for path in other:
            print("  " + safe(path))
        print("%s: NOTHING WAS JUDGED, and the changed files were not tested: a person reviews them" % judged)
        return 0, []
    if not collected and not unexpected:
        print("%s: NOTHING WAS JUDGED. It changes notes, search code or state, and no result file" % judged)
        return 0, []
    return None, sorted(collected)


def read_object(name):
    """The bytes of a git object, checked against its name; None when larger than the limit."""
    top = os.path.dirname(ROOT)
    size = git(top, "cat-file", "-s", name)
    if size is None:
        raise Refused("git object %s cannot be read" % name)
    if int(size) > MAX_BYTES:
        return None
    data = git(top, "cat-file", "blob", name)
    if data is None or blob(data, name) != name:
        raise Refused("git object %s cannot be read, or is not what its name says" % name)
    return data


def judge(collected, timeout):
    """Write each result into a fresh folder and run this checkout's checker on it."""
    counts = dict.fromkeys(("PASS", "VALID-BELOW", "FAIL", "ERROR", "NOT JUDGED"), 0)
    kinds = dict.fromkeys(("IMPROVES", "MATCHES", "REACHES"), 0)
    with tempfile.TemporaryDirectory() as scratch:
        neutral = os.path.join(scratch, "cwd")
        os.mkdir(neutral)
        for number, (problem, instance, name) in enumerate(collected):
            label = "%s %s" % (problem, instance)
            data = read_object(name)
            if data is None:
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
    print("self-test of the checkers in %s (nothing is judged)" % safe(ROOT))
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
    if "--timeout" in args[:-1]:
        at = args.index("--timeout")
        timeout = float(args[at + 1])
        del args[at : at + 2]
    if args == ["--self-test"]:
        return self_test(max(timeout, 600.0))
    number = args.pop(1) if len(args) == 4 and args[0] == "--pull-request" else None
    if len(args) != 3 or args[1] != "--expect":
        print("\n\n".join(__doc__.strip().split("\n\n")[1:5]))
        return 2
    revision, _, commit = args
    judged = "commit " + commit if number is None else "pull request %s, commit %s" % (safe(number), commit)
    top = os.path.dirname(ROOT)
    unexpected = []
    try:
        if not COMMIT.fullmatch(commit):
            raise Refused("--expect needs the pull request's full commit, 40 (or 64) lowercase hexadecimal digits")
        if number is not None and not re.fullmatch(r"[1-9][0-9]{0,8}", number):
            raise Refused("--pull-request needs a number")
        print("judging " + judged)
        base = require_default_branch()
        if number is not None:
            head = remote_pull_request(top, number)
            if head != commit:
                raise Refused("pull request %s is at commit %s, not the expected one" % (number, head))
            revision = commit
        found = None if revision.startswith("-") else commit_of(top, revision)
        if found is None:
            raise Refused("no such commit here: %s. Fetch the pull request first" % safe(revision))
        if found != commit:
            raise Refused("%s is commit %s, not the expected one. Fetch the pull request again" % (safe(revision), found))
        status, collected = collect(base, commit, judged, problems(), unexpected)
        for path in unexpected:
            print("UNEXPECTED %s: not judged; see the allowed paths in problems/verify_all.py" % safe(path))
        if status is not None:
            return status
        counts, kinds = judge(collected, timeout)
    except Refused as reason:
        print("REFUSED: %s. Nothing is certified" % reason)
        return 2
    if counts["VALID-BELOW"]:
        print("VALID-BELOW is not a pass: the file is valid but does not reach the recorded value")
    print(
        "%s: judged %d of %d: %d PASS (%d IMPROVES, %d MATCHES, %d REACHES), %d VALID-BELOW, %d FAIL, "
        "%d ERROR, %d NOT JUDGED, %d UNEXPECTED"
        % (
            judged,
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
    if not collected or unexpected or counts["FAIL"] or counts["ERROR"] or counts["NOT JUDGED"]:
        return 1
    return 3 if counts["VALID-BELOW"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
