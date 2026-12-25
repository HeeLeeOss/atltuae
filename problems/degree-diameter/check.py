"""Checker for problems/degree-diameter.

Usage: python -I -B check.py <path>/DD-<d>-<k>.txt

Decides one claim: the simple graph in the result file has `vertices`
vertices, no vertex of degree above `degree`, and a path of at most `diameter`
edges between every two vertices. So N(d, k), the largest order of such a
graph, is at least `vertices`. For every vertex the set of vertices within
1, 2, ..., k steps is computed exactly, as a bit mask; nothing is sampled.

The instance DD-<d>-<k> must be the file's name and must be in instances.tsv
beside this file, which holds the largest published order. The PASS line says
whether the file IMPROVES on it, MATCHES it, or is VALID-BELOW it.

Exit 0 and one line `PASS ...` (IMPROVES only for an open instance; MATCHES or
REACHES); exit 3 and `VALID-BELOW ...` when the claim is true but falls short
of the record, which is not a pass; exit 1 and `FAIL ...` when the file is well
formed and the claim is false; exit 2 and `ERROR ...` when it cannot be judged.
Standard library only. The working agent never edits this file.
"""

import os
import re
import sys

PROBLEM = "degree-diameter"
KEYS = ["degree", "diameter", "vertices", "edges"]
MAX_VERTICES = 5000

HERE = os.path.dirname(os.path.abspath(__file__))
RECORD = os.path.join(HERE, "instances.tsv")
MAX_BYTES = 8 * 1024 * 1024
INT = re.compile(r"0|[1-9][0-9]{0,8}")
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
        raise Malformed("the file is larger than 8 MiB")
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
        record[cells[0]] = (cells[1], cells[2], cells[3])
    return record


def compare(instance, row, new, best, smaller_is_better):
    """(exit code, line): the verdict on a valid file against the record.

    Only an `open` row can print IMPROVES. A calibration (or example) row has a
    known value to reproduce, so a file at least as good REACHES it (MATCHES
    when equal to a value recorded as an optimum). A valid file short of the
    recorded value is VALID-BELOW: not a pass, exit 3.
    """
    kind, status, _ = row
    if new != best and (new < best) != smaller_is_better:
        return 3, "VALID-BELOW %s %s %s (this file: %s)" % (PROBLEM, instance, best, new)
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


def check(path):
    header, body, from_name = read_result(path)
    degree = integer(header, "degree", 3, 20)
    diameter = integer(header, "diameter", 2, 10)
    vertices = integer(header, "vertices", 1, MAX_VERTICES)
    edges = integer(header, "edges", 0, MAX_VERTICES * 20)
    instance = "DD-%d-%d" % (degree, diameter)
    entry = expect_instance(read_record(), instance, from_name)
    lines = body.split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    if len(lines) != edges:
        raise Malformed("the body does not have exactly `edges` lines")
    near = [[] for _ in range(vertices)]
    seen = set()
    for number, line in enumerate(lines, 1):
        cells = line.split(" ")
        if len(cells) != 2 or not all(INT.fullmatch(cell) for cell in cells):
            raise Malformed("edge line %d is not two plain integers" % number)
        u, v = int(cells[0]), int(cells[1])
        if not u < v < vertices:
            raise Malformed("edge line %d is not u v with 0 <= u < v < vertices" % number)
        if (u, v) in seen:
            raise Malformed("edge line %d repeats an edge" % number)
        seen.add((u, v))
        near[u].append(v)
        near[v].append(u)
    for v in range(vertices):
        if len(near[v]) > degree:  # verdict: a degree is too large
            raise Invalid("vertex %d has degree %d" % (v, len(near[v])))
    ball = [1 << v for v in range(vertices)]
    for _ in range(diameter):
        wider = []
        for v in range(vertices):
            mask = ball[v]
            for u in near[v]:
                mask |= ball[u]
            wider.append(mask)
        ball = wider
    full = (1 << vertices) - 1
    for v in range(vertices):
        missing = full ^ ball[v]
        if missing:  # verdict: two vertices are too far apart
            other = (missing & -missing).bit_length() - 1
            raise Invalid("no path of at most %d edges joins vertices %d and %d" % (diameter, v, other))
    return compare(instance, entry, vertices, int(entry[2]), smaller_is_better=False)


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
