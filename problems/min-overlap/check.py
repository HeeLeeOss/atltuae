"""Checker for problems/min-overlap.

Usage: python -I -B check.py <path>/<instance>.txt

Decides one claim about a step function h on [0, 2]. The interval is cut into
`steps` cells of width w = 2/steps, and h takes the value a_i / D on cell i,
where D is `denominator` and a_0 .. a_{steps-1} are the integers in the body,
each between 0 and D. The checker requires

    the integral of h over [0, 2] to be exactly 1, that is 2 * sum(a) == steps * D,

and computes, in exact integer arithmetic,

    M(h) = sup over real k of the integral over [0, 2] of (1 - h(x)) * h(x + k) dx,

with h taken as 0 outside [0, 2]. Both factors are constant on the same grid,
so the integral is linear in k between multiples of w and the supremum is the
largest value at k = j * w, namely w / D^2 * sum over i of (D - a_i) * a_{i+j}.
All of them are computed by one exact big-integer product, and the claim
holds when M(h) equals the fraction in the `bound` header.

What M(h) bounds is stated in PROBLEM.md: by the published theorem quoted
there, every admissible h bounds the minimum overlap constant from above.
This checker certifies the value M(h), not that theorem.

The instance is the file's name and must be in instances.tsv beside this
file, which holds a published upper bound as a decimal. M(h) is rounded UP to
that many decimals and compared with it. An open row prints IMPROVES or
MATCHES; a published value to reproduce prints REACHES, never IMPROVES,
because better values are already published.

Exit 0 and one line `PASS ...` (IMPROVES only for an open instance; MATCHES or
REACHES); exit 3 and `VALID-BELOW ...` when the claim is true but falls short
of the record, which is not a pass; exit 1 and `FAIL ...` when the file is well
formed and the claim is false; exit 2 and `ERROR ...` when it cannot be judged.
Standard library only. The working agent never edits this file.
"""

import os
import re
import sys
from fractions import Fraction

PROBLEM = "min-overlap"
KEYS = ["steps", "denominator", "bound"]
MAX_STEPS = 1_000_000
BIG = re.compile(r"0|[1-9][0-9]{0,11}")
FRACTION = re.compile(r"([1-9][0-9]{0,99999})/([1-9][0-9]{0,99999})")
DECIMAL = re.compile(r"0\.([0-9]{1,15})")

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


def correlations(a, denominator):
    """Return c[k] = sum over i of (D - a_i) * a_{i + m - 1 - k}, for k = 0 .. 2m - 2."""
    m = len(a)
    width = ((m * denominator * denominator).bit_length() + 8) // 8
    x = int.from_bytes(b"".join((denominator - v).to_bytes(width, "little") for v in a), "little")
    y = int.from_bytes(b"".join(v.to_bytes(width, "little") for v in reversed(a)), "little")
    raw = (x * y).to_bytes(width * (2 * m), "little")
    return [int.from_bytes(raw[k * width : (k + 1) * width], "little") for k in range(2 * m - 1)]


def round_up(value, places):
    scaled = -(-value.numerator * 10**places // value.denominator)
    return "%d.%0*d" % (scaled // 10**places, places, scaled % 10**places)


def check(path):
    header, body, from_name = read_result(path)
    steps = integer(header, "steps", 1, MAX_STEPS)
    value = header["denominator"]
    if not BIG.fullmatch(value) or int(value) < 1:
        raise Malformed("denominator must be an integer from 1 to 10^12 - 1")
    denominator = int(value)
    record = read_record()
    if from_name not in record:
        raise Malformed("instance %s is not in this problem's record" % from_name)
    row = record[from_name]
    best = row[2]
    match = DECIMAL.fullmatch(best)
    if not match:
        raise Malformed("this problem's record has a malformed value")
    match = FRACTION.fullmatch(header["bound"])
    if not match:
        raise Malformed("bound must be written p/q with positive integers p and q")
    claimed = Fraction(int(match.group(1)), int(match.group(2)))
    if "%d/%d" % (claimed.numerator, claimed.denominator) != header["bound"]:
        raise Malformed("bound must be written in lowest terms")
    cells = [cell for cell in body.replace("\n", " ").split(" ") if cell]
    if len(cells) != steps:
        raise Malformed("the body does not have exactly `steps` heights")
    a = []
    for cell in cells:
        if not BIG.fullmatch(cell) or int(cell) > denominator:
            raise Malformed("a height is not an integer from 0 to the denominator")
        a.append(int(cell))
    if 2 * sum(a) != steps * denominator:  # verdict: h does not integrate to 1
        raise Invalid("the integral of h is not 1")
    actual = Fraction(2 * max(correlations(a, denominator)), steps * denominator * denominator)
    if actual != claimed:  # verdict: the bound header is not M(h)
        raise Invalid("M(h) rounded up to 12 decimals is %s; the bound header differs" % round_up(actual, 12))
    places = len(best) - 2
    new = round_up(actual, places)
    code, line = compare(from_name, row, new, best, smaller_is_better=True)
    return code, line + "; certifies only the computed M(h)"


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
