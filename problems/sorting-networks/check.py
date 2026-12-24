"""Checker for problems/sorting-networks.

Usage: python -I -B check.py <path>/<size|depth>-<channels>.txt

Decides one claim: the comparator network in the result file, applied in
the order written, sorts every input on `channels` channels, and has exactly
the stated `size` (number of comparators) and `depth` (layers when each
comparator runs as early as the ones before it on its channels allow).

By the 0-1 principle a network sorts every input exactly when it sorts all
2^channels inputs of zeros and ones. All are tried at once: wire i holds a
2^channels-bit integer whose bit x is bit i of input x.

The instance is size-<channels> or depth-<channels>: the file's name says
which measure is being worked, and instances.tsv beside this file holds the
best published value of that measure. The PASS line says whether the file
IMPROVES on it, MATCHES it, or is VALID-BELOW it.

Exit 0 and one line `PASS ...` (IMPROVES only for an open instance; MATCHES or
REACHES); exit 3 and `VALID-BELOW ...` when the claim is true but falls short
of the record, which is not a pass; exit 1 and `FAIL ...` when the file is well
formed and the claim is false; exit 2 and `ERROR ...` when it cannot be judged.
Standard library only. The working agent never edits this file.
"""

import os
import re
import sys

PROBLEM = "sorting-networks"
KEYS = ["channels", "size", "depth"]
MAX_CHANNELS = 24
MAX_SIZE = 1000
PAIR = re.compile(r"(0|[1-9][0-9]?),(0|[1-9][0-9]?)")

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


def wire_pattern(i, channels):
    """The integer whose bit x is bit i of x, for 0 <= x < 2**channels."""
    half = 1 << i
    value = ((1 << half) - 1) << half
    period = half << 1
    total = 1 << channels
    while period < total:
        value |= value << period
        period <<= 1
    return value


def check(path):
    header, body, from_name = read_result(path)
    channels = integer(header, "channels", 2, MAX_CHANNELS)
    size = integer(header, "size", 0, MAX_SIZE)
    depth = integer(header, "depth", 0, MAX_SIZE)
    measure = from_name.split("-")[0]
    if measure not in ("size", "depth"):
        raise Malformed("the file name must be size-<channels>.txt or depth-<channels>.txt")
    instance = "%s-%d" % (measure, channels)
    entry = expect_instance(read_record(), instance, from_name)
    comparators = []
    for token in body.replace("\n", " ").split(" "):
        if not token:
            continue
        match = PAIR.fullmatch(token)
        if not match:
            raise Malformed("a comparator is not written as i,j")
        low, high = int(match.group(1)), int(match.group(2))
        if not (low < high < channels):
            raise Malformed("a comparator needs 0 <= i < j < channels")
        comparators.append((low, high))
        if len(comparators) > MAX_SIZE:
            raise Malformed("outside this checker's limits (see PROBLEM.md, Result file)")
    if len(comparators) != size:
        raise Invalid("the network has %d comparators, the header says %d" % (len(comparators), size))
    layer = [0] * channels
    for low, high in comparators:
        layer[low] = layer[high] = max(layer[low], layer[high]) + 1
    if max(layer) != depth:
        raise Invalid("the network has depth %d, the header says %d" % (max(layer), depth))
    wires = [wire_pattern(i, channels) for i in range(channels)]
    for low, high in comparators:
        a, b = wires[low], wires[high]
        wires[low], wires[high] = a & b, a | b
    for i in range(channels - 1):
        wrong = wires[i] & ~wires[i + 1]
        if wrong:  # verdict: some 0-1 input is left unsorted
            x = (wrong & -wrong).bit_length() - 1
            vector = "".join(str((x >> c) & 1) for c in range(channels))
            raise Invalid(
                "input %s (channel 0 first) is left unsorted at channels %d and %d" % (vector, i, i + 1)
            )
    return compare(instance, entry, size if measure == "size" else depth, int(entry[2]), smaller_is_better=True)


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
