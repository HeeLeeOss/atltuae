"""Checker for problems/erdos-happy-ending (Erdos problem 107, the 'happy ending' problem).

Usage: python -I -B check.py <path>/ES-<k>.txt

Decides one claim: the `points` integer points in the result file are in
general position (no three on a line, so also no two equal) and no `k` of them
are the vertices of a convex k-gon. Such a set shows f(k) >= points + 1, where
f(k) is the least number such that every f(k) points in the plane with no three
on a line contain k points in convex position.

The search for a convex k-gon is exhaustive: for every point p taken as the
lowest vertex (least y, then least x) it follows every chain of left turns
through the points above p in angular order and closes it back to p. It uses
exact integer arithmetic only. A file that passes therefore contains no convex
k-gon at all, not merely none that a heuristic found.

The instance ES-<k> must be the file's name and must be in instances.tsv beside
this file, which holds the best published lower bound for f(k). The PASS line
says whether the file IMPROVES on it, MATCHES it, or is VALID-BELOW it.

Exit 0 and one line `PASS ...` (IMPROVES only for an open instance; MATCHES or
REACHES); exit 3 and `VALID-BELOW ...` when the claim is true but falls short
of the record, which is not a pass; exit 1 and `FAIL ...` when the file is well
formed and the claim is false; exit 2 and `ERROR ...` when it cannot be judged.
Standard library only. The working agent never edits this file.
"""

import os
import re
import sys

PROBLEM = "erdos-happy-ending"
KEYS = ["k", "points"]
MAX_POINTS = 80
MAX_COORD = 10**9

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


def read_points(body, count):
    """Exactly `count` lines of two decimal integers each, single spaces, |value| <= MAX_COORD."""
    lines = body.split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    if len(lines) != count:
        raise Malformed("the body must have exactly one line per point, as many as `points` says")
    points = []
    for line in lines:
        parts = line.split(" ")
        if len(parts) != 2 or not all(SIGNED.fullmatch(part) for part in parts):
            raise Malformed("each point must be two decimal integers separated by one space")
        x, y = int(parts[0]), int(parts[1])
        if abs(x) > MAX_COORD or abs(y) > MAX_COORD or parts[0] == "-0" or parts[1] == "-0":
            raise Malformed("a coordinate is outside this checker's limits (see PROBLEM.md, Result file)")
        points.append((x, y))
    return points


def cross(o, a, b):
    """Twice the signed area of triangle o, a, b: > 0 for a left (counter-clockwise) turn."""
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def collinear_triple(points):
    n = len(points)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                if cross(points[i], points[j], points[k]) == 0:
                    return i, j, k
    return None


def convex_polygon(points, k):
    """Indices of k points in convex position, or None. Points must be in general position.

    For each anchor p, the other vertices of a convex polygon whose lowest vertex
    is p lie strictly above p (or level with it and to its right) and, read
    counter-clockwise from p, appear in increasing angle around p. best[(i, j)]
    is the most vertices of a chain p, ..., i, j that turns left at every inner
    vertex; the chain closes into a convex polygon when i, j, p is a left turn.
    """
    n = len(points)
    for a in range(n):
        p = points[a]
        above = [i for i in range(n) if (points[i][1], points[i][0]) > (p[1], p[0])]
        if len(above) < k - 1:
            continue
        # Increasing angle around p: i comes before j when p, i, j is a left turn.
        # All are within a half-plane, so this comparison is a strict total order.
        order = []
        for i in above:
            spot = 0
            while spot < len(order) and cross(p, points[order[spot]], points[i]) > 0:
                spot += 1
            order.insert(spot, i)
        m = len(order)
        best = {}
        back = {}
        for jj in range(m):
            j = order[jj]
            for ii in range(jj):
                i = order[ii]
                # The chain p, i, j has 3 vertices and turns left at i, since i precedes j.
                value, parent = 3, None
                for hh in range(ii):
                    h = order[hh]
                    if best[(h, i)] + 1 > value and cross(points[h], points[i], points[j]) > 0:
                        value, parent = best[(h, i)] + 1, h
                best[(i, j)] = value
                back[(i, j)] = parent
                if value >= k and cross(points[i], points[j], p) > 0:
                    chain = [j, i]
                    while back[(chain[-1], chain[-2])] is not None:
                        chain.append(back[(chain[-1], chain[-2])])
                    # Any k vertices of a convex polygon are themselves in convex position.
                    return sorted([a] + chain)[:k]
    return None


def check(path):
    header, body, from_name = read_result(path)
    k = integer(header, "k", 4, 12)
    count = integer(header, "points", 1, MAX_POINTS)
    instance = "ES-%d" % k
    entry = expect_instance(read_record(), instance, from_name)
    points = read_points(body, count)
    triple = collinear_triple(points)
    if triple is not None:  # verdict: three points on a line (or two equal points)
        raise Invalid("points %d,%d,%d lie on one line (or coincide)" % triple)
    polygon = convex_polygon(points, k)
    if polygon is not None:  # verdict: k points in convex position
        raise Invalid("points %s are the vertices of a convex %d-gon" % (",".join(map(str, polygon)), k))
    return compare(instance, entry, count + 1, int(entry[2]), smaller_is_better=False)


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
