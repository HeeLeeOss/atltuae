"""Checker for problems/ramsey-witnesses.

Usage: python -I -B check.py <path>/R-<s>-<t>.txt

Decides one claim: the graph in the result file (one line in graph6 format)
has `vertices` vertices, contains no clique of `s` vertices, and contains no
independent set of `t` vertices. Colouring its edges red and its non-edges
blue gives a two-colouring of the complete graph on `vertices` vertices with
no red K_s and no blue K_t, so R(s,t) >= vertices + 1.

The clique search is exhaustive (branch on each vertex, keep its later
neighbours, prune when too few remain). It stops with ERROR, never with a
verdict, if it would visit more than MAX_NODES search nodes.

The instance R-<s>-<t> must be the file's name and must be in instances.tsv
beside this file, which holds the best published lower bound for R(s, t).
The PASS line says whether the file IMPROVES on it, MATCHES it, or is
VALID-BELOW it.

Exit 0 and one line `PASS ...` (IMPROVES only for an open instance; MATCHES or
REACHES); exit 3 and `VALID-BELOW ...` when the claim is true but falls short
of the record, which is not a pass; exit 1 and `FAIL ...` when the file is well
formed and the claim is false; exit 2 and `ERROR ...` when it cannot be judged.
Standard library only. The working agent never edits this file.
"""

import os
import re
import sys

PROBLEM = "ramsey-witnesses"
KEYS = ["s", "t", "vertices"]
MAX_VERTICES = 256
MAX_NODES = 20_000_000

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


def popcount(x):
    return bin(x).count("1")


def decode_graph6(text):
    """Return (vertex count, adjacency bit masks). Strict: no header, padding bits zero."""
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
        raise Malformed("outside this checker's limits (see PROBLEM.md, Result file)")
    if count > MAX_VERTICES:
        raise Malformed("outside this checker's limits (see PROBLEM.md, Result file)")
    pairs = count * (count - 1) // 2
    if len(rest) != (pairs + 5) // 6:
        raise Malformed("the graph6 string has the wrong length for its vertex count")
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


def find_clique(adjacency, size, budget):
    """Return `size` mutually adjacent vertices, or None. Exhaustive within the budget."""

    def grow(chosen, candidates, needed):
        if needed == 0:
            return chosen
        while candidates:
            budget[0] -= 1
            if budget[0] < 0:
                raise Malformed("outside this checker's limits: the clique search is too large")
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
    header, body, from_name = read_result(path)
    s = integer(header, "s", 3, 20)
    t = integer(header, "t", 3, 20)
    vertices = integer(header, "vertices", 1, MAX_VERTICES)
    instance = "R-%d-%d" % (s, t)
    entry = expect_instance(read_record(), instance, from_name)
    lines = [line for line in body.split("\n") if line]
    if len(lines) != 1:
        raise Malformed("the body must be exactly one graph6 string")
    count, adjacency = decode_graph6(lines[0])
    if count != vertices:
        raise Invalid("the graph has %d vertices, the header says %d" % (count, vertices))
    budget = [MAX_NODES]
    clique = find_clique(adjacency, s, budget)
    if clique is not None:  # verdict: a clique of size s exists
        raise Invalid("vertices %s form a clique of size %d" % (",".join(map(str, clique)), s))
    full = (1 << count) - 1
    complement = [full ^ adjacency[v] ^ (1 << v) for v in range(count)]
    independent = find_clique(complement, t, budget)
    if independent is not None:  # verdict: an independent set of size t exists
        raise Invalid(
            "vertices %s form an independent set of size %d" % (",".join(map(str, independent)), t)
        )
    return compare(instance, entry, vertices + 1, int(entry[2]), smaller_is_better=False)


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
