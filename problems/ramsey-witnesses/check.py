"""Checker for problems/ramsey-witnesses.

Usage: python check.py <result-file>

Decides one claim: the graph in the result file (one line in graph6 format)
has `vertices` vertices, contains no clique of `s` vertices, and contains no
independent set of `t` vertices. Colouring its edges red and its non-edges
blue then gives a two-colouring of the complete graph on `vertices`
vertices with no red K_s and no blue K_t, so R(s,t) >= vertices + 1.

The search for a clique is exhaustive (branch on each vertex, keep only its
later neighbours, prune when too few remain); nothing is sampled.

Exit 0 and one line `PASS ...` when the claim holds; exit 1 and `FAIL ...`
when the file is well formed but the claim is false; exit 2 and `ERROR ...`
when the file cannot be judged. Standard library only. Do not edit: the
working agent never changes this file (docs/problem-batch.md).
"""

import re
import sys

PROBLEM = "ramsey-witnesses"
KEYS = ["s", "t", "vertices"]
MAX_BYTES = 8 * 1024 * 1024
MAX_VERTICES = 2048
INT = re.compile(r"0|[1-9][0-9]{0,8}")


class Malformed(Exception):
    pass


class Invalid(Exception):
    pass


def read_result(path):
    try:
        with open(path, "rb") as handle:
            raw = handle.read(MAX_BYTES + 1)
    except OSError as error:
        raise Malformed("cannot read the file: " + str(error.strerror))
    if len(raw) > MAX_BYTES:
        raise Malformed("the file is larger than 8 MiB")
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        raise Malformed("the file is not ASCII")
    text = text.replace("\r\n", "\n")
    if "\r" in text or "\t" in text:
        raise Malformed("the file contains a carriage return or a tab")
    head, sep, body = text.partition("\n\n")
    if not sep:
        raise Malformed("no blank line after the header")
    header = {}
    order = []
    for line in head.split("\n"):
        name, colon, value = line.partition(":")
        if not colon:
            raise Malformed("header line without a colon")
        name = name.strip()
        if name in header:
            raise Malformed("header key repeated: " + name)
        header[name] = value.strip()
        order.append(name)
    if order[0] != "problem":
        raise Malformed("the first header line must be 'problem'")
    if header["problem"] != PROBLEM:
        raise Malformed("this file is for another problem")
    if sorted(order) != sorted(["problem"] + KEYS):
        raise Malformed("header keys must be exactly: problem, " + ", ".join(KEYS))
    return header, body


def integer(header, key, low, high):
    value = header[key]
    if not INT.fullmatch(value):
        raise Malformed(key + " is not a plain decimal integer")
    number = int(value)
    if number < low or number > high:
        raise Malformed("%s must be between %d and %d" % (key, low, high))
    return number


def popcount(x):
    return bin(x).count("1")


def decode_graph6(text):
    """Return (vertex count, adjacency bit masks). Strict: no header, no padding bits set."""
    if not text or any(not (63 <= ord(ch) <= 126) for ch in text):
        raise Malformed("the graph is not a graph6 string")
    values = [ord(ch) - 63 for ch in text]
    if values[0] != 63:
        count, rest = values[0], values[1:]
    elif len(values) >= 4 and values[1] != 63:
        count = (values[1] << 12) | (values[2] << 6) | values[3]
        rest = values[4:]
        if count < 63:
            raise Malformed("the graph6 vertex count is not in its shortest form")
    else:
        raise Malformed("graphs this large are outside this checker's limits")
    pairs = count * (count - 1) // 2
    if len(rest) != (pairs + 5) // 6:
        raise Malformed("the graph6 string has the wrong length for %d vertices" % count)
    bits = 0
    for value in rest:
        bits = (bits << 6) | value
    spare = len(rest) * 6 - pairs
    if bits & ((1 << spare) - 1):
        raise Malformed("the graph6 padding bits are not zero")
    bits >>= spare
    adjacency = [0] * count
    position = pairs - 1
    for j in range(1, count):
        for i in range(j):
            if (bits >> position) & 1:
                adjacency[i] |= 1 << j
                adjacency[j] |= 1 << i
            position -= 1
    return count, adjacency


def find_clique(adjacency, size):
    """Return a list of `size` mutually adjacent vertices, or None. Exhaustive."""

    def grow(chosen, candidates, needed):
        if needed == 0:
            return chosen
        while candidates:
            if popcount(candidates) < needed:
                return None
            v = (candidates & -candidates).bit_length() - 1
            candidates ^= 1 << v
            found = grow(chosen + [v], candidates & adjacency[v], needed - 1)
            if found is not None:
                return found
        return None

    return grow([], (1 << len(adjacency)) - 1, size)


def check(path):
    header, body = read_result(path)
    s = integer(header, "s", 2, 64)
    t = integer(header, "t", 2, 64)
    vertices = integer(header, "vertices", 1, MAX_VERTICES)
    lines = body.split()
    if len(lines) != 1:
        raise Malformed("the body must be exactly one graph6 string")
    count, adjacency = decode_graph6(lines[0])
    if count != vertices:
        raise Invalid("the graph has %d vertices, the header says vertices: %d" % (count, vertices))
    clique = find_clique(adjacency, s)
    if clique is not None:
        raise Invalid("vertices %s form a clique of size %d" % (",".join(map(str, clique)), s))
    full = (1 << count) - 1
    complement = [full ^ adjacency[v] ^ (1 << v) for v in range(count)]
    independent = find_clique(complement, t)
    if independent is not None:
        raise Invalid(
            "vertices %s form an independent set of size %d" % (",".join(map(str, independent)), t)
        )
    return "s=%d t=%d vertices=%d bound=R(%d,%d)>=%d" % (s, t, vertices, s, t, vertices + 1)


def main(argv):
    if len(argv) != 2:
        print("ERROR %s usage: python check.py <result-file>" % PROBLEM)
        return 2
    try:
        summary = check(argv[1])
    except Malformed as error:
        print("ERROR %s %s" % (PROBLEM, error))
        return 2
    except Invalid as error:
        print("FAIL %s %s" % (PROBLEM, error))
        return 1
    except Exception as error:  # never let an internal fault look like a pass
        print("ERROR %s internal: %s" % (PROBLEM, type(error).__name__))
        return 2
    print("PASS %s %s" % (PROBLEM, summary))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
