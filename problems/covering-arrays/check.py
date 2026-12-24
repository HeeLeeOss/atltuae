"""Checker for problems/covering-arrays.

Usage: python check.py <result-file>

Decides one claim: the array in the result file has `rows` rows and `factors`
columns over the symbols 0..symbols-1, and every choice of `strength` columns
shows every one of the symbols**strength tuples in at least one row. That is
a covering array CA(rows; strength, factors, symbols), so
CAN(strength, factors, symbols) <= rows.

Every set of `strength` columns is tried; nothing is sampled.

Exit 0 and one line `PASS ...` when the claim holds; exit 1 and `FAIL ...`
when the file is well formed but the claim is false; exit 2 and `ERROR ...`
when the file cannot be judged. Standard library only. Do not edit: the
working agent never changes this file (docs/problem-batch.md).
"""

import itertools
import math
import re
import sys

PROBLEM = "covering-arrays"
KEYS = ["strength", "factors", "symbols", "rows"]
MAX_BYTES = 8 * 1024 * 1024
MAX_WORK = 400_000_000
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
    strength = integer(header, "strength", 2, 6)
    factors = integer(header, "factors", strength, 100_000)
    symbols = integer(header, "symbols", 2, 64)
    rows = integer(header, "rows", 1, 1_000_000)
    work = math.comb(factors, strength) * rows
    if work > MAX_WORK:
        raise Malformed("outside this checker's limits: C(factors, strength) * rows > %d" % MAX_WORK)
    lines = body.split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    if len(lines) != rows:
        raise Invalid("the body has %d rows, the header says rows: %d" % (len(lines), rows))
    table = []
    for number, line in enumerate(lines, 1):
        cells = line.split(" ")
        if len(cells) != factors:
            raise Malformed("row %d has %d entries, the header says factors: %d" % (number, len(cells), factors))
        row = []
        for cell in cells:
            if not INT.fullmatch(cell) or int(cell) >= symbols:
                raise Malformed("row %d has an entry outside 0..%d" % (number, symbols - 1))
            row.append(int(cell))
        table.append(row)
    columns = [tuple(row[c] for row in table) for c in range(factors)]
    needed = symbols**strength
    if rows < needed:
        raise Invalid("%d rows cannot show all %d tuples" % (rows, needed))
    for chosen in itertools.combinations(range(factors), strength):
        seen = set(zip(*(columns[c] for c in chosen)))
        if len(seen) != needed:
            for missing in itertools.product(range(symbols), repeat=strength):
                if missing not in seen:
                    break
            raise Invalid(
                "columns %s never show the tuple %s"
                % (",".join(map(str, chosen)), ",".join(map(str, missing)))
            )
    return "CA(%d;%d,%d,%d) bound=CAN(%d,%d,%d)<=%d" % (
        rows,
        strength,
        factors,
        symbols,
        strength,
        factors,
        symbols,
        rows,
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
