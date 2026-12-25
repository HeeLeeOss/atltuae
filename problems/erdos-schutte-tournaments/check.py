"""Checker for problems/erdos-schutte-tournaments (Erdos problem 902, Schutte's tournament problem).

Usage: python -I -B check.py <path>/T-<k>.txt

Decides one claim: the `vertices` x `vertices` table of 0s and 1s in the result
file is a tournament (row i, column j is 1 exactly when i beats j; every pair
plays once; nobody plays themself) in which every set of k vertices is beaten
by one other vertex (Schutte's property S_k). Such a tournament shows
f(k) <= vertices, where f(k) is the least order of a tournament with S_k.

Every set of k vertices is checked: the vertices beating all of them are
computed exactly as a bit mask, extended one vertex at a time; a set whose mask
is empty is a counterexample (and so is any set containing it).

The instance T-<k> must be the file's name and must be in instances.tsv beside
this file, which holds the best published upper bound for f(k). The PASS line
says whether the file IMPROVES on it (fewer vertices), MATCHES it, or is
VALID-BELOW it (more vertices).

Exit 0 and one line `PASS ...` (IMPROVES only for an open instance; MATCHES or
REACHES); exit 3 and `VALID-BELOW ...` when the claim is true but falls short
of the record, which is not a pass; exit 1 and `FAIL ...` when the file is well
formed and the claim is false; exit 2 and `ERROR ...` when it cannot be judged.
Standard library only. The working agent never edits this file.
"""

import os
import re
import sys

PROBLEM = "erdos-schutte-tournaments"
KEYS = ["k", "vertices"]
MAX_VERTICES = 100

HERE = os.path.dirname(os.path.abspath(__file__))
RECORD = os.path.join(HERE, "instances.tsv")
MAX_BYTES = 1024 * 1024
INT = re.compile(r"0|[1-9][0-9]{0,8}")
SIGNED = re.compile(r"-?(0|[1-9][0-9]{0,9})")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,63}")
PRINTABLE = frozenset(range(0x20, 0x7F)) | {0x0A}


class Malformed(Exception):
    """The file cannot be judged (exit 2)."""


class Invalid(Exception):
    """The file is well formed and its claim is false (exit 1)."""


def read_result(path):
    """Return (header, body, instance name from the file name).

    The file must be printable ASCII with LF or CRLF line ends: any other byte
    (escape codes, NUL, form feed, tab) is refused, and no part of the file is
    ever echoed in a message.
    """
    name = os.path.basename(path)
    if not name.endswith(".txt") or not NAME.fullmatch(name[:-4]):
        raise Malformed("the file name must be <instance>.txt, letters, digits and hyphens")
    try:
        with open(path, "rb") as handle:
            raw = handle.read(MAX_BYTES + 1)
    except OSError:
        raise Malformed("cannot read the file")
    if len(raw) > MAX_BYTES:
        raise Malformed("the file is larger than 1 MiB")
    raw = raw.replace(b"\r\n", b"\n")
    if any(byte not in PRINTABLE for byte in raw):
        raise Malformed("the file contains a byte that is not printable ASCII")
    text = raw.decode("ascii")
    head, sep, body = text.partition("\n\n")
    if not sep:
        raise Malformed("no blank line after the header")
    header = {}
    order = []
    for line in head.split("\n"):
        key, colon, value = line.partition(":")
        if not colon:
            raise Malformed("a header line has no colon")
        key = key.strip()
        if key in header:
            raise Malformed("a header key is repeated")
        header[key] = value.strip()
        order.append(key)
    if order[0] != "problem" or header["problem"] != PROBLEM:
        raise Malformed("the first header line must be 'problem: %s'" % PROBLEM)
    if sorted(order) != sorted(["problem"] + KEYS):
        raise Malformed("the header keys must be exactly: problem, " + ", ".join(KEYS))
    return header, body, name[:-4]


def integer(header, key, low, high):
    value = header[key]
    if not INT.fullmatch(value):
        raise Malformed(key + " is not a plain decimal integer")
    number = int(value)
    if number < low or number > high:
        raise Malformed("%s must be between %d and %d" % (key, low, high))
    return number


def read_record():
    """The instances this problem's record admits: name -> (kind, status, best).

    Read from instances.tsv beside this checker, so the threshold to beat is
    always the default branch's, never the result file's.
    """
    try:
        with open(RECORD, "rb") as handle:
            lines = handle.read().decode("ascii").replace("\r\n", "\n").split("\n")
    except (OSError, UnicodeDecodeError):
        raise Malformed("this problem's record (instances.tsv) cannot be read")
    if lines[0] != "instance\tkind\tstatus\tbest\tsource":
        raise Malformed("this problem's record (instances.tsv) has the wrong header")
    record = {}
    for line in lines[1:]:
        if not line:
            continue
        cells = line.split("\t")
        if len(cells) != 5 or cells[0] in record or cells[1] not in ("calibration", "open", "example"):
            raise Malformed("this problem's record (instances.tsv) is malformed")
        if not INT.fullmatch(cells[3]):
            raise Malformed("this problem's record (instances.tsv) is malformed")
        record[cells[0]] = (cells[1], cells[2], cells[3])
    return record


def compare(instance, row, new, best, smaller_is_better):
    """(exit code, line): the verdict on a valid file against the record.

    Only an `open` row can print IMPROVES. A calibration (or example) row has a
    known value to reproduce, so a file at least as good REACHES it (MATCHES
    when equal to a value recorded as an optimum). A file that beats a value
    recorded as `exact` contradicts it, so that is an ERROR, exit 2. A valid file short of the
    recorded value is VALID-BELOW: not a pass, exit 3.
    """
    kind, status, _ = row
    if new != best and (new < best) != smaller_is_better:
        return 3, "VALID-BELOW %s %s %s (this file: %s)" % (PROBLEM, instance, best, new)
    if kind != "open" and status == "exact" and new != best:
        # Beating a value recorded as exact contradicts it: the checker or the record is wrong.
        return 2, "ERROR %s %s this file (%s) beats the value recorded as exact (%s): the checker or the record is wrong" % (
            PROBLEM, instance, new, best)
    if kind == "open" and new != best:
        verdict = "IMPROVES %s -> %s" % (best, new)
    elif kind != "open" and (new != best or status == "published"):
        verdict = "REACHES %s (this file: %s)" % (best, new)
    else:
        verdict = "MATCHES %s" % best
    return 0, "PASS %s %s %s" % (PROBLEM, instance, verdict)


def expect_instance(record, derived, from_name):
    """The instance named by the file's contents must be the file's name, and in the record."""
    if derived != from_name:
        raise Malformed("the file name does not match its contents: expected %s.txt" % derived)
    if derived not in record:
        raise Malformed("instance %s is not in this problem's record" % derived)
    return record[derived]


def read_tournament(body, n):
    """Return beaten_by[j], the bit mask of the vertices that beat j. Refuses anything that is not a tournament."""
    lines = body.split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    if len(lines) != n:
        raise Malformed("the body must have exactly one row per vertex, as many as `vertices` says")
    for line in lines:
        if len(line) != n or any(ch not in "01" for ch in line):
            raise Malformed("each row must be `vertices` characters, each 0 or 1")
    beaten_by = [0] * n
    for i in range(n):
        if lines[i][i] != "0":
            raise Malformed("not a tournament: a vertex beats itself")
        for j in range(i + 1, n):
            if (lines[i][j] == "1") == (lines[j][i] == "1"):
                raise Malformed("not a tournament: a pair plays no game, or two")
            if lines[i][j] == "1":
                beaten_by[j] |= 1 << i
            else:
                beaten_by[i] |= 1 << j
    return beaten_by


def undominated_set(beaten_by, k):
    """k vertices that no vertex beats all of, or None. Exhaustive over every k-set."""
    n = len(beaten_by)

    def extend(chosen, mask, start):
        if not mask:
            rest = [v for v in range(n) if v not in chosen]
            return sorted(chosen + rest[: k - len(chosen)])
        if len(chosen) == k:
            return None
        for v in range(start, n - (k - len(chosen)) + 1):
            found = extend(chosen + [v], mask & beaten_by[v], v + 1)
            if found is not None:
                return found
        return None

    return extend([], (1 << n) - 1, 0)


def check(path):
    header, body, from_name = read_result(path)
    k = integer(header, "k", 1, 4)
    n = integer(header, "vertices", 1, MAX_VERTICES)
    if n <= k:
        raise Malformed("vertices must be more than k (with fewer, the property is empty or impossible)")
    instance = "T-%d" % k
    entry = expect_instance(read_record(), instance, from_name)
    beaten_by = read_tournament(body, n)
    found = undominated_set(beaten_by, k)
    if found is not None:  # verdict: some k vertices are not all beaten by one vertex
        raise Invalid("no vertex beats all of vertices %s" % ",".join(map(str, found)))
    return compare(instance, entry, n, int(entry[2]), smaller_is_better=True)


def main(argv):
    if len(argv) != 2:
        print("ERROR %s usage: python check.py <result-file>" % PROBLEM)
        return 2
    try:
        code, line = check(argv[1])
    except Malformed as error:
        print("ERROR %s %s" % (PROBLEM, error))
        return 2
    except Invalid as error:
        print("FAIL %s %s" % (PROBLEM, error))
        return 1
    except Exception as error:  # never let an internal fault look like a pass
        print("ERROR %s internal: %s" % (PROBLEM, type(error).__name__))
        return 2
    print(line)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
