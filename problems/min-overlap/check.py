"""Checker for problems/min-overlap.

Usage: python check.py <result-file>

Decides one claim about a step function h on [0, 2]. The interval is cut into
`steps` cells of width w = 2/steps, and h takes the value a_i / D on cell i,
where D is `denominator` and a_0 .. a_{steps-1} are the integers in the body,
each between 0 and D. The checker requires

    the integral of h over [0, 2] to be exactly 1, that is 2 * sum(a) == steps * D,

and computes, in exact integer arithmetic,

    M(h) = sup over real k of the integral over [0, 2] of (1 - h(x)) * h(x + k) dx,

with h taken as 0 outside [0, 2]. Because both factors are constant on the
same grid, this integral is linear in k between multiples of w, so the
supremum is the largest of its values at k = j * w for integers j, namely
w / D^2 * sum over i of (D - a_i) * a_{i+j}. All of them are computed (by one
exact big-integer product), and the claim holds when M(h) equals the
fraction in the `bound` header.

What M(h) bounds is stated in PROBLEM.md: by the published result cited
there, every admissible h gives an upper bound for the minimum overlap
constant. This checker certifies the value M(h), not that result.

Exit 0 and one line `PASS ...` when the claim holds; exit 1 and `FAIL ...`
when the file is well formed but the claim is false; exit 2 and `ERROR ...`
when the file cannot be judged. Standard library only. Do not edit: the
working agent never changes this file (docs/problem-batch.md).
"""

import re
import sys
from fractions import Fraction

PROBLEM = "min-overlap"
KEYS = ["steps", "denominator", "bound"]
MAX_BYTES = 8 * 1024 * 1024
INT = re.compile(r"0|[1-9][0-9]{0,8}")
BIG = re.compile(r"0|[1-9][0-9]{0,11}")
FRACTION = re.compile(r"([1-9][0-9]{0,99})/([1-9][0-9]{0,99})")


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


def correlations(a, denominator):
    """Return c[k] = sum over i of (D - a_i) * a_{i + m - 1 - k}, for k = 0 .. 2m - 2."""
    m = len(a)
    width = ((m * denominator * denominator).bit_length() + 8) // 8
    x = int.from_bytes(b"".join((denominator - v).to_bytes(width, "little") for v in a), "little")
    y = int.from_bytes(b"".join(v.to_bytes(width, "little") for v in reversed(a)), "little")
    raw = (x * y).to_bytes(width * (2 * m), "little")
    return [int.from_bytes(raw[k * width : (k + 1) * width], "little") for k in range(2 * m - 1)]


def check(path):
    header, body = read_result(path)
    steps = integer(header, "steps", 1, 1_000_000)
    value = header["denominator"]
    if not BIG.fullmatch(value) or int(value) < 1:
        raise Malformed("denominator must be an integer from 1 to 10^12 - 1")
    denominator = int(value)
    match = FRACTION.fullmatch(header["bound"])
    if not match:
        raise Malformed("bound must be written p/q with positive integers p and q")
    claimed = Fraction(int(match.group(1)), int(match.group(2)))
    if "%d/%d" % (claimed.numerator, claimed.denominator) != header["bound"]:
        raise Malformed("bound must be written in lowest terms")
    cells = body.split()
    if len(cells) != steps:
        raise Malformed("the body has %d heights, the header says steps: %d" % (len(cells), steps))
    a = []
    for cell in cells:
        if not BIG.fullmatch(cell) or int(cell) > denominator:
            raise Malformed("a height is not an integer from 0 to the denominator")
        a.append(int(cell))
    if 2 * sum(a) != steps * denominator:
        raise Invalid("the integral of h is %s, not 1" % Fraction(2 * sum(a), steps * denominator))
    best = max(correlations(a, denominator))
    actual = Fraction(2 * best, steps * denominator * denominator)
    if actual != claimed:
        raise Invalid("M(h) is %d/%d, the header says bound: %s" % (actual.numerator, actual.denominator, header["bound"]))
    ceiling = -(-actual.numerator * 10**9 // actual.denominator)
    return "steps=%d denominator=%d bound=%s ceil9=%d.%09d" % (
        steps,
        denominator,
        header["bound"],
        ceiling // 10**9,
        ceiling % 10**9,
    )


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
