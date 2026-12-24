"""Checker for problems/matmul-rank.

Usage: python -I -B check.py <path>/<n>x<m>x<p>-<Q|Z|GF2>.txt

Decides one claim: the `rank` products in the result file give a bilinear
algorithm for multiplying an n x m matrix A by an m x p matrix B over
`field`: Q (rational coefficients), Z (integer coefficients only, exact over
the integers) or GF2 (coefficients 0 and 1, arithmetic mod 2). Product r is

    P_r = (sum of U_r[a][b] * A[a][b]) * (sum of V_r[c][d] * B[c][d])

and C[i][j] = sum over r of W_r[i][j] * P_r. The claim holds exactly when

    sum over r of U_r[a][b] * V_r[c][d] * W_r[i][j]
        = 1 if a == i and b == c and d == j, else 0

for every one of the (n m)(m p)(n p) index choices; every one is computed
in exact arithmetic. So the rank of <n,m,p> over that field is at most rank.

The instance <n>x<m>x<p>-<field> must be the file's name and must be in
instances.tsv beside this file, which holds the best published rank. The
PASS line says whether the file IMPROVES on it, MATCHES it, or is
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
from fractions import Fraction

PROBLEM = "matmul-rank"
KEYS = ["field", "n", "m", "p", "rank"]
MAX_SIDE = 6
MAX_RANK = 400
MAX_TERMS = 5_000_000
RATIONAL = re.compile(r"-?(0|[1-9][0-9]{0,17})(/[1-9][0-9]{0,17})?")
WHOLE = re.compile(r"-?(0|[1-9][0-9]{0,17})")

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


def coefficients(text, count, field, where):
    cells = [cell for cell in text.split(" ") if cell]
    if len(cells) != count:
        raise Malformed("%s does not have exactly %d entries" % (where, count))
    values = []
    for cell in cells:
        if field == "GF2":
            if cell not in ("0", "1"):
                raise Malformed("%s has an entry that is not 0 or 1" % where)
            values.append(int(cell))
        elif field == "Z":
            if not WHOLE.fullmatch(cell):
                raise Malformed("%s has an entry that is not an integer" % where)
            values.append(int(cell))
        else:
            if not RATIONAL.fullmatch(cell):
                raise Malformed("%s has an entry that is not an integer or a fraction" % where)
            values.append(Fraction(cell))
    return [(index, value) for index, value in enumerate(values) if value != 0]


def check(path):
    header, body, from_name = read_result(path)
    field = header["field"]
    if field not in ("Q", "Z", "GF2"):
        raise Malformed("field must be Q, Z or GF2")
    n = integer(header, "n", 1, MAX_SIDE)
    m = integer(header, "m", 1, MAX_SIDE)
    p = integer(header, "p", 1, MAX_SIDE)
    rank = integer(header, "rank", 0, MAX_RANK)
    instance = "%dx%dx%d-%s" % (n, m, p, field)
    entry = expect_instance(read_record(), instance, from_name)
    lines = body.split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    if len(lines) != rank:
        raise Invalid("the body has %d products, the header says %d" % (len(lines), rank))
    total = {}
    work = 0
    for number, line in enumerate(lines, 1):
        parts = line.split("|")
        if len(parts) != 3:
            raise Malformed("product %d is not written as U | V | W" % number)
        u = coefficients(parts[0], n * m, field, "product %d U" % number)
        v = coefficients(parts[1], m * p, field, "product %d V" % number)
        w = coefficients(parts[2], n * p, field, "product %d W" % number)
        work += len(u) * len(v) * len(w)
        if work > MAX_TERMS:
            raise Malformed("outside this checker's limits (see PROBLEM.md, Result file)")
        for x, ux in u:
            for y, vy in v:
                uv = ux * vy
                for z, wz in w:
                    key = (x, y, z)
                    total[key] = total.get(key, 0) + uv * wz
    for a in range(n):
        for b in range(m):
            for d in range(p):
                value = total.pop((a * m + b, b * p + d, a * p + d), 0)
                if field == "GF2":
                    value %= 2
                if value != 1:  # verdict: a term of the product is missing or wrong
                    raise Invalid(
                        "the coefficient of A[%d][%d] B[%d][%d] in C[%d][%d] is %s, not 1"
                        % (a, b, b, d, a, d, value)
                    )
    for (x, y, z), value in sorted(total.items()):
        if field == "GF2":
            value %= 2
        if value != 0:  # verdict: a term that must cancel does not
            raise Invalid(
                "the coefficient of A[%d][%d] B[%d][%d] in C[%d][%d] is %s, not 0"
                % (x // m, x % m, y // p, y % p, z // p, z % p, value)
            )
    return compare(instance, entry, rank, int(entry[2]), smaller_is_better=True)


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
