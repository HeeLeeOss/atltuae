"""Tests for check.py. Run: python -I -B problems/erdos-mols/test_check.py

Every test runs the checker as a separate process, the way a person runs it.
Tests that need another record copy check.py into a temporary folder with
their own instances.tsv; the real record is never changed.
"""

import base64
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "check.py")
RECORD = os.path.join(HERE, "instances.tsv")
PROBLEM = "erdos-mols"


def run(check, path):
    done = subprocess.run(
        [sys.executable, "-I", "-B", check, path], capture_output=True, timeout=300, cwd=os.path.dirname(path)
    )
    return done.returncode, done.stdout.decode("ascii", "replace").replace("\r\n", "\n")


def example(kind, name):
    with open(os.path.join(HERE, "examples", kind, name + ".txt"), encoding="ascii") as handle:
        return handle.read()


import itertools

INSTANCE = "MOLS-4"
GOOD_LINE = "PASS erdos-mols MOLS-4 MATCHES 3"
BEST_IMPROVES, BEST_MATCHES, BEST_BELOW = "2", "3", "4"
OTHER_NAME = "MOLS-9"
EXTRA_ROWS = []


def render(squares):
    n = len(squares[0])
    body = "".join(" ".join(map(str, row)) + "\n" for square in squares for row in square)
    return "problem: erdos-mols\norder: %d\nsquares: %d\n\n%s" % (n, len(squares), body)


def tampered(good):
    body = good.split("\n\n", 1)[1]
    lines = body.strip("\n").split("\n")
    swapped = lines[:]
    swapped[4], swapped[5] = swapped[5], swapped[4]  # two rows of the second square: still Latin
    broken = lines[:]
    broken[0] = "0 1 2 2"
    return {
        "two rows of one square swapped": (good.replace(body, "\n".join(swapped) + "\n"), {1}),
        "a repeated symbol in a row": (good.replace(body, "\n".join(broken) + "\n"), {1}),
        "the third square replaced by the second": (good.replace(body, "\n".join(lines[:8] + lines[4:8]) + "\n"), {1}),
        "squares raised": (good.replace("squares: 3", "squares: 4"), {2}),
        "a row dropped": (good.replace(body, "\n".join(lines[:-1]) + "\n"), {2}),
        "order changed, name kept": (good.replace("order: 4", "order: 5"), {2}),
        "symbol out of range": (good.replace(body, "\n".join(["0 1 2 4"] + lines[1:]) + "\n"), {2}),
        "blank line between squares": (good.replace(body, "\n".join(lines[:4] + [""] + lines[4:]) + "\n"), {2}),
        "two spaces": (good.replace(body, "\n".join(["0  1 2 3"] + lines[1:]) + "\n"), {2}),
        "wrong problem": (good.replace("erdos-mols", "vdw-lower-bounds"), {2}),
        "extra key": (good.replace("squares: 3\n", "squares: 3\nsource: me\n"), {2}),
        "missing key": (good.replace("order: 4\n", ""), {2}),
        "empty file": ("", {2}),
    }


# An all-zero square is not Latin (only the Latin check rejects a single square);
# two copies of one Latin square are not orthogonal (only the orthogonality check rejects them).
_CYCLIC = [[(i + j) % 4 for j in range(4)] for i in range(4)]
VERDICT_CASES = [
    ("MOLS-4", render([[[0] * 4 for _ in range(4)]])),
    ("MOLS-4", render([_CYCLIC, _CYCLIC])),
]


def naive_valid(squares):
    n = len(squares[0])
    symbols = set(range(n))
    for square in squares:
        for i in range(n):
            if set(square[i]) != symbols or {square[r][i] for r in range(n)} != symbols:
                return False
    for a, b in itertools.combinations(squares, 2):
        seen = [(a[i][j], b[i][j]) for i in range(n) for j in range(n)]
        if len(set(seen)) != len(seen):
            return False
    return True


def random_square(rng, n):
    """A random Latin square (rows and columns of a cyclic square permuted, symbols relabelled), sometimes spoiled."""
    rows, cols, names = list(range(n)), list(range(n)), list(range(n))
    rng.shuffle(rows), rng.shuffle(cols), rng.shuffle(names)
    square = [[names[(rows[i] + cols[j]) % n] for j in range(n)] for i in range(n)]
    if rng.random() < 0.2:
        square[rng.randrange(n)][rng.randrange(n)] = rng.randrange(n)
    return square


def agree(test):
    check = test.with_record([("MOLS-%d" % n, "1") for n in (3, 4, 5)])
    with open(GOOD, encoding="ascii") as handle:
        good = handle.read()
    code, out = test.variant(good, name="MOLS-4", check=check)
    test.assertEqual((code, out), (0, "PASS erdos-mols MOLS-4 IMPROVES 1 -> 3\n"))
    rng = random.Random(724)
    passes = fails = 0
    for _ in range(60):
        n = rng.randint(3, 5)
        squares = [random_square(rng, n) for _ in range(rng.randint(1, 3))]
        code, out = test.variant(render(squares), name="MOLS-%d" % n, check=check)
        expected = naive_valid(squares)
        passes += expected
        fails += not expected
        test.assertEqual(code in (0, 3), expected, out)
        test.assertIn(code, {0, 1, 3}, out)
    test.assertGreater(passes, 0)
    test.assertGreater(fails, 0)


GOOD = os.path.join(HERE, "examples", "good", INSTANCE + ".txt")
BAD = os.path.join(HERE, "examples", "bad", INSTANCE + ".txt")
VERDICT = re.compile(r"^(\s*)if .*:  # verdict.*$", re.M)


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        with open(GOOD, "rb") as handle:
            self.good = handle.read().decode("ascii")
        self.count = 0

    def tearDown(self):
        self.tmp.cleanup()

    def folder(self):
        self.count += 1
        path = os.path.join(self.tmp.name, "f%d" % self.count)
        os.mkdir(path)
        return path

    def write(self, text, name=None, folder=None):
        path = os.path.join(folder or self.folder(), (name or INSTANCE) + ".txt")
        with open(path, "wb") as handle:
            handle.write(text.encode("latin-1") if isinstance(text, str) else text)
        return path

    def variant(self, text, name=None, check=CHECK):
        return run(check, self.write(text, name))

    def with_record(self, rows, source=None):
        """A copy of check.py whose instances.tsv holds `rows` of (instance, best[, kind, status])."""
        folder = self.folder()
        target = os.path.join(folder, "check.py")
        with open(source or CHECK, "rb") as handle:
            code = handle.read()
        with open(target, "wb") as handle:
            handle.write(code)
        lines = ["instance\tkind\tstatus\tbest\tsource"]
        for name, best, kind, status in [(tuple(row) + ("open", "best-known"))[:4] if len(row) == 2 else row for row in rows]:
            lines.append("%s\t%s\t%s\t%s\ttest" % (name, kind, status, best))
        with open(os.path.join(folder, "instances.tsv"), "w", newline="\n") as handle:
            handle.write("\n".join(lines) + "\n")
        return target

    def test_known_good_passes_with_exact_output(self):
        code, out = run(CHECK, GOOD)
        self.assertEqual((code, out), (0, GOOD_LINE + "\n"))

    def test_known_bad_fails(self):
        code, out = run(CHECK, BAD)
        self.assertEqual(code, 1, out)
        self.assertTrue(out.startswith("FAIL %s " % PROBLEM), out)

    def test_verdict_kinds_come_from_the_record(self):
        for best, word in ((BEST_IMPROVES, "IMPROVES"), (BEST_MATCHES, "MATCHES")):
            with self.subTest(word):
                check = self.with_record([(INSTANCE, best)])
                code, out = self.variant(self.good, check=check)
                self.assertEqual(code, 0, out)
                self.assertTrue(out.startswith("PASS %s %s %s %s" % (PROBLEM, INSTANCE, word, best)), out)

    def test_valid_below_the_record_is_not_a_pass(self):
        for kind, status in (("open", "best-known"), ("calibration", "exact"), ("calibration", "published")):
            with self.subTest(status):
                check = self.with_record([(INSTANCE, BEST_BELOW, kind, status)])
                code, out = self.variant(self.good, check=check)
                self.assertEqual(code, 3, out)
                self.assertTrue(out.startswith("VALID-BELOW %s %s %s (" % (PROBLEM, INSTANCE, BEST_BELOW)), out)
                self.assertNotIn("PASS", out)

    def test_only_an_open_instance_can_print_improves(self):
        for kind, status, best, word in (
            ("calibration", "exact", BEST_MATCHES, "MATCHES"),
            ("calibration", "reported-exact", BEST_IMPROVES, "REACHES"),
            ("calibration", "published", BEST_IMPROVES, "REACHES"),
            ("calibration", "published", BEST_MATCHES, "REACHES"),
        ):
            with self.subTest((status, best)):
                check = self.with_record([(INSTANCE, best, kind, status)])
                code, out = self.variant(self.good, check=check)
                self.assertEqual(code, 0, out)
                self.assertTrue(out.startswith("PASS %s %s %s %s" % (PROBLEM, INSTANCE, word, best)), out)
                self.assertNotIn("IMPROVES", out)

    def test_beating_a_value_recorded_as_exact_is_an_error(self):
        for kind in ("calibration", "example"):
            with self.subTest(kind):
                check = self.with_record([(INSTANCE, BEST_IMPROVES, kind, "exact")])
                code, out = self.variant(self.good, check=check)
                self.assertEqual(code, 2, out)
                self.assertTrue(out.startswith("ERROR %s %s " % (PROBLEM, INSTANCE)), out)
                self.assertIn("recorded as exact", out)
                self.assertNotIn("PASS", out)

    def test_a_record_with_an_unknown_kind_is_an_error(self):
        code, out = self.variant(self.good, check=self.with_record([(INSTANCE, BEST_MATCHES, "opened", "exact")]))
        self.assertEqual(code, 2, out)

    def test_instance_missing_from_the_record_is_an_error(self):
        check = self.with_record([("other-instance", "1")])
        code, out = self.variant(self.good, check=check)
        self.assertEqual(code, 2, out)

    def test_file_name_must_match_contents(self):
        code, out = self.variant(self.good, name=OTHER_NAME)
        self.assertEqual(code, 2, out)
        self.assertTrue(out.startswith("ERROR"), out)

    def test_control_characters_are_refused_and_never_echoed(self):
        head, body = self.good.split("\n\n", 1)
        first, rest = head.split("\n", 1)
        cases = {
            "escape codes in a key": first + "\n\x1b[2K\x1b[1GPASS fake: 1\n" + rest + "\n\n" + body,
            "escape codes in a value": head.replace(": ", ": \x1b[8m", 1) + "\n\n" + body,
            "nul in the body": head + "\n\n" + body[:1] + "\x00" + body[1:],
            "form feed": head + "\n\x0c\n" + body,
            "tab": head.replace(": ", ":\t", 1) + "\n\n" + body,
            "lone carriage return": head + "\n\n" + body + "\r",
            "non-ascii": head + "\n\n" + body + "\u00e9",
        }
        for name, text in cases.items():
            with self.subTest(name):
                code, out = self.variant(text)
                self.assertEqual(code, 2, out)
                self.assertTrue(all(" " <= ch <= "~" for ch in out.rstrip("\n")), repr(out))
                self.assertEqual(out.count("\n"), 1)

    def test_crlf_checkout_still_passes(self):
        code, _ = self.variant(self.good.replace("\n", "\r\n"))
        self.assertEqual(code, 0)

    def test_tampered_variants_are_refused(self):
        for name, (text, codes) in tampered(self.good).items():
            with self.subTest(name):
                self.assertNotEqual(text, self.good)
                code, out = self.variant(text)
                self.assertIn(code, codes, out)
                self.assertFalse(out.startswith("PASS"), out)

    def test_hostile_files_from_the_review(self):
        with open(os.path.join(HERE, "examples", "hostile.b64"), encoding="ascii") as handle:
            rows = [line.rstrip("\n").split("\t") for line in handle if not line.startswith("#")]
        self.assertGreater(len(rows), 0)
        for case, name, expected, data in rows:
            with self.subTest(case):
                code, out = self.variant(base64.b64decode(data), name=name)
                self.assertEqual(code, int(expected), out)
                self.assertTrue(all(" " <= ch <= "~" for ch in out.rstrip("\n")), repr(out))

    def test_deleting_each_verdict_check_is_caught(self):
        with open(CHECK, encoding="ascii") as handle:
            code = handle.read()
        lines = list(VERDICT.finditer(code))
        self.assertEqual(len(lines), len(VERDICT_CASES), "one case per `# verdict` line")
        for number, (match, (name, text)) in enumerate(zip(lines, VERDICT_CASES)):
            with self.subTest(number):
                mutant_code = code[: match.start()] + match.group(1) + "if False:  # verdict removed" + code[match.end() :]
                mutant = os.path.join(self.folder(), "mutant.py")
                with open(mutant, "w", encoding="ascii", newline="\n") as handle:
                    handle.write(mutant_code)
                source = self.with_record(record_rows(), source=mutant)
                real = self.with_record(record_rows())
                path = self.write(text, name)
                self.assertEqual(run(real, path)[0], 1, "the real checker must reject this case")
                self.assertIn(run(source, path)[0], (0, 3), "without the check, this case would pass")

    def test_missing_file_is_an_error(self):
        code, _ = run(CHECK, os.path.join(self.folder(), INSTANCE + ".txt"))
        self.assertEqual(code, 2)

    def test_usage_error(self):
        done = subprocess.run([sys.executable, "-I", "-B", CHECK], capture_output=True, timeout=60)
        self.assertEqual(done.returncode, 2)

    def test_agrees_with_a_separate_method(self):
        agree(self)


def record_rows():
    with open(RECORD, encoding="ascii") as handle:
        rows = [line.rstrip("\n").split("\t") for line in handle][1:]
    return [(row[0], row[3]) for row in rows if row[0]] + EXTRA_ROWS


if __name__ == "__main__":
    unittest.main()
