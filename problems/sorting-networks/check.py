"""Checker for problems/sorting-networks.

Usage: python check.py <result-file>

Decides one claim: the comparator network in the result file, applied in the
order given, sorts every input on `channels` channels, and has exactly the
stated `size` (number of comparators) and `depth` (layers when each
comparator runs as early as the ones before it allow).

By the 0-1 principle a network sorts every input exactly when it sorts all
2^channels inputs of zeros and ones. All of them are tried at once: wire i
holds a 2^channels-bit integer whose bit x is bit i of input x.

Exit 0 and one line `PASS ...` when the claim holds; exit 1 and `FAIL ...`
when the file is well formed but the claim is false; exit 2 and `ERROR ...`
when the file cannot be judged. Standard library only. Do not edit: the
working agent never changes this file (docs/problem-batch.md).
"""

import re
import sys

PROBLEM = "sorting-networks"
KEYS = ["channels", "size", "depth"]
MAX_BYTES = 8 * 1024 * 1024
MAX_CHANNELS = 24
INT = re.compile(r"0|[1-9][0-9]{0,8}")
PAIR = re.compile(r"(0|[1-9][0-9]?),(0|[1-9][0-9]?)")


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
    header, body = read_result(path)
    channels = integer(header, "channels", 2, MAX_CHANNELS)
    size = integer(header, "size", 0, 100_000)
    depth = integer(header, "depth", 0, 100_000)
    comparators = []
    for token in body.split():
        match = PAIR.fullmatch(token)
        if not match:
            raise Malformed("a comparator is not written as i,j")
        low, high = int(match.group(1)), int(match.group(2))
        if not (low < high < channels):
            raise Malformed("comparator %s needs 0 <= i < j < channels" % token)
        comparators.append((low, high))
    if len(comparators) != size:
        raise Invalid("the network has %d comparators, the header says size: %d" % (len(comparators), size))
    layer = [0] * channels
    for low, high in comparators:
        layer[low] = layer[high] = max(layer[low], layer[high]) + 1
    actual_depth = max(layer)
    if actual_depth != depth:
        raise Invalid("the network has depth %d, the header says depth: %d" % (actual_depth, depth))
    wires = [wire_pattern(i, channels) for i in range(channels)]
    for low, high in comparators:
        a, b = wires[low], wires[high]
        wires[low], wires[high] = a & b, a | b
    for i in range(channels - 1):
        wrong = wires[i] & ~wires[i + 1]
        if wrong:
            x = (wrong & -wrong).bit_length() - 1
            vector = "".join(str((x >> c) & 1) for c in range(channels))
            raise Invalid(
                "input %s (channel 0 first) is left unsorted at channels %d and %d"
                % (vector, i, i + 1)
            )
    return "channels=%d size=%d depth=%d" % (channels, size, depth)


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
