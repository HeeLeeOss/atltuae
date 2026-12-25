"""Checker for problems/erdos-property-b (Erdos problem 901, hypergraphs without Property B).

Usage: python -I -B check.py <path>/B-<n>.txt

Decides one claim: the `edges` lines of the result file are distinct sets of
exactly `uniformity` vertices from 0..vertices-1, and no colouring of the
vertices with two colours leaves every edge with both colours (the hypergraph
does not have Property B). Such a hypergraph shows m(n) <= edges, where m(n) is
the least number of edges of an n-uniform hypergraph without Property B.

The search for a proper two-colouring is exhaustive: depth-first over the
vertices, the first vertex fixed to one colour (swapping the two colours of a
proper colouring gives another), pruning only a branch in which some edge is
already one colour throughout, and forcing the last vertex of an edge whose
other vertices all have one colour. It stops with ERROR, never with a verdict,
if it would visit more than MAX_NODES search nodes.

The instance B-<n> must be the file's name and must be in instances.tsv beside
this file, which holds the best published upper bound for m(n). The PASS line
says whether the file IMPROVES on it (fewer edges), MATCHES it, or is
VALID-BELOW it (more edges).

Exit 0 and one line `PASS ...` (IMPROVES only for an open instance; MATCHES or
REACHES); exit 3 and `VALID-BELOW ...` when the claim is true but falls short
of the record, which is not a pass; exit 1 and `FAIL ...` when the file is well
formed and the claim is false; exit 2 and `ERROR ...` when it cannot be judged.
Standard library only. The working agent never edits this file.
"""

import os
import re
import sys

PROBLEM = "erdos-property-b"
KEYS = ["uniformity", "vertices", "edges"]
MAX_VERTICES = 64
MAX_EDGES = 500
MAX_NODES = 1_000_000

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


def read_edges(body, count, size, vertices):
    """Exactly `count` lines, each `size` vertex numbers in increasing order, no line repeated."""
    lines = body.split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    if len(lines) != count:
        raise Malformed("the body must have exactly one line per edge, as many as `edges` says")
    edges = []
    seen = set()
    for line in lines:
        parts = line.split(" ")
        if len(parts) != size or not all(INT.fullmatch(part) for part in parts):
            raise Malformed("each edge must be `uniformity` vertex numbers separated by single spaces")
        edge = tuple(int(part) for part in parts)
        if any(a >= b for a, b in zip(edge, edge[1:])):
            raise Malformed("the vertices of an edge must be distinct and in increasing order")
        if edge[-1] >= vertices:
            raise Malformed("a vertex number is not below `vertices`")
        if edge in seen:
            raise Malformed("an edge is listed twice")
        seen.add(edge)
        edges.append(edge)
    return edges


def proper_colouring(vertices, edges, budget):
    """A list of colours (0 or 1) leaving no edge one colour, or None. Exhaustive within the budget."""
    size = len(edges[0])
    incident = [[] for _ in range(vertices)]
    for number, edge in enumerate(edges):
        for v in edge:
            incident[v].append(number)
    count = [[0] * len(edges), [0] * len(edges)]
    colour = [-1] * vertices
    trail = []
    order = sorted(range(vertices), key=lambda v: (-len(incident[v]), v))

    def assign(v, c):
        """Colour v with c; False if that makes some edge one colour throughout."""
        colour[v] = c
        trail.append(v)
        fine = True
        for e in incident[v]:
            count[c][e] += 1
            if count[c][e] == size:
                fine = False
        return fine

    def undo(mark):
        while len(trail) > mark:
            v = trail.pop()
            c = colour[v]
            for e in incident[v]:
                count[c][e] -= 1
            colour[v] = -1

    def propagate(start):
        """Force the last vertex of each edge whose other vertices share one colour."""
        position = start
        while position < len(trail):
            v = trail[position]
            position += 1
            c = colour[v]
            for e in incident[v]:
                if count[c][e] == size - 1 and count[1 - c][e] == 0:
                    for w in edges[e]:
                        if colour[w] == -1:
                            if not assign(w, 1 - c):
                                return False
                            break
        return True

    def pick():
        """An uncoloured vertex of the edge nearest to being one colour, or None when all are coloured."""
        best, choice = -1, None
        for e, edge in enumerate(edges):
            red, blue = count[0][e], count[1][e]
            if red and blue:
                continue
            filled = red + blue
            if filled > best:
                for w in edge:
                    if colour[w] == -1:
                        best, choice = filled, w
                        break
        if choice is None:
            for w in order:
                if colour[w] == -1:
                    return w
        return choice

    def search():
        budget[0] -= 1
        if budget[0] < 0:
            raise Malformed("outside this checker's limits: the colouring search is too large")
        v = pick()
        if v is None:
            return True
        for c in (0, 1):
            mark = len(trail)
            if assign(v, c) and propagate(mark) and search():
                return True
            undo(mark)
        return False

    if assign(order[0], 0) and propagate(0) and search():
        return [max(c, 0) for c in colour]
    return None


def check(path):
    header, body, from_name = read_result(path)
    size = integer(header, "uniformity", 2, 9)
    vertices = integer(header, "vertices", 1, MAX_VERTICES)
    count = integer(header, "edges", 1, MAX_EDGES)
    instance = "B-%d" % size
    entry = expect_instance(read_record(), instance, from_name)
    edges = read_edges(body, count, size, vertices)
    colouring = proper_colouring(vertices, edges, [MAX_NODES])
    if colouring is not None:  # verdict: a two-colouring leaves every edge with both colours
        first = [str(v) for v in range(vertices) if colouring[v] == 0]
        raise Invalid("colouring vertices %s one colour and the rest the other leaves no edge one colour" % ",".join(first))
    return compare(instance, entry, count, int(entry[2]), smaller_is_better=True)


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
