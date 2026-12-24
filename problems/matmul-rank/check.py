"""Checker for problems/matmul-rank.

Usage: python check.py <result-file>

Decides one claim: the `rank` products in the result file give a bilinear
algorithm for multiplying an n x m matrix A by an m x p matrix B over the
field `field` (Q, the rationals, or GF2, the integers mod 2). Product r is

    P_r = (sum of U_r[a][b] * A[a][b]) * (sum of V_r[c][d] * B[c][d])

and the algorithm sets C[i][j] = sum over r of W_r[i][j] * P_r. The claim
holds exactly when this C equals A B for every A and B, that is when

    sum over r of U_r[a][b] * V_r[c][d] * W_r[i][j]
        = 1 if a == i and b == c and d == j, else 0

for every one of the (n m)(m p)(n p) index choices. Every one is computed
in exact arithmetic (fractions, or integers mod 2). So the rank of the
<n,m,p> matrix multiplication tensor over that field is at most `rank`.

Exit 0 and one line `PASS ...` when the claim holds; exit 1 and `FAIL ...`
when the file is well formed but the claim is false; exit 2 and `ERROR ...`
when the file cannot be judged. Standard library only. Do not edit: the
working agent never changes this file (docs/problem-batch.md).
"""

import re
import sys
from fractions import Fraction

PROBLEM = "matmul-rank"
KEYS = ["field", "n", "m", "p", "rank"]
MAX_BYTES = 8 * 1024 * 1024
MAX_WORK = 50_000_000
INT = re.compile(r"0|[1-9][0-9]{0,8}")
RATIONAL = re.compile(r"-?(0|[1-9][0-9]{0,17})(/[1-9][0-9]{0,17})?")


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


def coefficients(text, count, field, where):
    cells = text.split()
    if len(cells) != count:
        raise Malformed("%s has %d entries, %d are needed" % (where, len(cells), count))
    values = []
    for cell in cells:
        if field == "GF2":
            if cell not in ("0", "1"):
                raise Malformed("%s has an entry that is not 0 or 1" % where)
            values.append(int(cell))
        else:
            if not RATIONAL.fullmatch(cell):
                raise Malformed("%s has an entry that is not an integer or a fraction" % where)
            values.append(Fraction(cell))
    return [(index, value) for index, value in enumerate(values) if value != 0]


def check(path):
    header, body = read_result(path)
    field = header["field"]
    if field not in ("Q", "GF2"):
        raise Malformed("field must be Q or GF2")
    n = integer(header, "n", 1, 16)
    m = integer(header, "m", 1, 16)
    p = integer(header, "p", 1, 16)
    rank = integer(header, "rank", 0, 10_000)
    lines = body.split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    if len(lines) != rank:
        raise Invalid("the body has %d products, the header says rank: %d" % (len(lines), rank))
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
        if work > MAX_WORK:
            raise Malformed("outside this checker's limits: more than %d nonzero terms" % MAX_WORK)
        for x, ux in u:
            for y, vy in v:
                uv = ux * vy
                for z, wz in w:
                    key = (x, y, z)
                    total[key] = total.get(key, 0) + uv * wz
    for a in range(n):
        for b in range(m):
            for d in range(p):
                key = (a * m + b, b * p + d, a * p + d)
                value = total.pop(key, 0)
                if field == "GF2":
                    value %= 2
                if value != 1:
                    raise Invalid(
                        "the coefficient of A[%d][%d] B[%d][%d] in C[%d][%d] is %s, not 1"
                        % (a, b, b, d, a, d, value)
                    )
    for (x, y, z), value in sorted(total.items()):
        if field == "GF2":
            value %= 2
        if value != 0:
            raise Invalid(
                "the coefficient of A[%d][%d] B[%d][%d] in C[%d][%d] is %s, not 0"
                % (x // m, x % m, y // p, y % p, z // p, z % p, value)
            )
    return "field=%s format=<%d,%d,%d> rank=%d bound=R(<%d,%d,%d>)<=%d" % (
        field,
        n,
        m,
        p,
        rank,
        n,
        m,
        p,
        rank,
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
