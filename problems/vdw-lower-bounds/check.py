"""Checker for problems/vdw-lower-bounds.

Usage: python check.py <result-file>

Decides one claim: the colouring in the result file colours 1..n with `colours`
colours and contains no monochromatic arithmetic progression of `ap-length`
terms, so W(colours, ap-length) >= n + 1.

Exit 0 and one line `PASS ...` when the claim holds; exit 1 and `FAIL ...`
when the file is well formed but the claim is false; exit 2 and `ERROR ...`
when the file cannot be judged. Standard library only. Do not edit: the
working agent never changes this file (docs/problem-batch.md).
"""

import re
import sys

PROBLEM = "vdw-lower-bounds"
KEYS = ["colours", "ap-length", "n"]
MAX_BYTES = 8 * 1024 * 1024
MAX_N = 1_000_000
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


def check(path):
    header, body = read_result(path)
    colours = integer(header, "colours", 2, 10)
    length = integer(header, "ap-length", 3, 64)
    n = integer(header, "n", 1, MAX_N)
    digits = "".join(body.split())
    if len(digits) != n:
        raise Malformed("the body has %d colour digits, the header says n: %d" % (len(digits), n))
    allowed = "0123456789"[:colours]
    if any(ch not in allowed for ch in digits):
        raise Malformed("a colour digit is outside 0..%d" % (colours - 1))
    # Bit i of masks[c] is set when integer i + 1 has colour c.
    masks = []
    for colour in allowed:
        masks.append(int(digits[::-1].replace(colour, "X").translate(_KEEP_X), 2) if digits else 0)
    # A monochromatic progression a, a+d, ..., a+(k-1)d of colour c exists exactly
    # when bit a-1 survives the AND of masks[c] shifted by 0, d, ..., (k-1)d.
    for d in range(1, (n - 1) // (length - 1) + 1):
        for c, mask in enumerate(masks):
            acc = mask
            for j in range(1, length):
                acc &= mask >> (j * d)
                if not acc:
                    break
            if acc:
                start = (acc & -acc).bit_length()
                raise Invalid(
                    "colour %d has the progression %d, %d, ... (difference %d, %d terms)"
                    % (c, start, start + d, d, length)
                )
    return "colours=%d ap-length=%d n=%d bound=W(%d,%d)>=%d" % (
        colours,
        length,
        n,
        colours,
        length,
        n + 1,
    )


# Maps the marker X to 1 and every other digit to 0, for building bit masks.
_KEEP_X = str.maketrans({**{d: "0" for d in "0123456789"}, "X": "1"})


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
