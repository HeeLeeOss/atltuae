"""Tests for check.py. Run: python -I -B problems/matmul-rank/test_check.py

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
PROBLEM = "matmul-rank"


def run(check, path):
    done = subprocess.run(
        [sys.executable, "-I", "-B", check, path], capture_output=True, timeout=300, cwd=os.path.dirname(path)
    )
    return done.returncode, done.stdout.decode("ascii", "replace").replace("\r\n", "\n")


def example(kind, name):
    with open(os.path.join(HERE, "examples", kind, name + ".txt"), encoding="ascii") as handle:
        return handle.read()


INSTANCE = "2x2x2-Z"
GOOD_LINE = "PASS matmul-rank 2x2x2-Z MATCHES 7"
BEST_IMPROVES, BEST_MATCHES, BEST_BELOW = "8", "7", "6"
OTHER_NAME = "2x2x2-Q"
EXTRA_ROWS = []
LAST = "0 1 0 -1 | 0 0 1 1 | 1 0 0 0\n"


def tampered(good):
    return {
        "product deleted, rank kept": (good.replace(LAST, ""), {1}),
        "product deleted, rank lowered": (good.replace(LAST, "").replace("rank: 7", "rank: 6"), {1}),
        "coefficient scaled": (good.replace(LAST, LAST.replace("| 1 0 0 0", "| 2 0 0 0")), {1}),
        "fraction over Z": (good.replace(LAST, LAST.replace("| 1 0 0 0", "| 1/2 0 0 0")), {2}),
        "format changed, name kept": (good.replace("p: 2", "p: 3"), {2}),
        "field changed, name kept": (good.replace("field: Z", "field: Q"), {2}),
        "unknown field": (good.replace("field: Z", "field: R"), {2}),
        "missing bar": (good.replace(LAST, LAST.replace(" | 1 0 0 0", " 1 0 0 0")), {2}),
        "float entry": (good.replace(LAST, LAST.replace("| 1 0 0 0", "| 1.0 0 0 0")), {2}),
        "wrong problem": (good.replace("matmul-rank", "min-overlap"), {2}),
        "extra key": (good.replace("rank: 7\n", "rank: 7\nnew: yes\n"), {2}),
        "missing key": (good.replace("m: 2\n", ""), {2}),
        "empty file": ("", {2}),
    }


# The first case doubles a term that must be 1; the second adds a term that must cancel.
VERDICT_CASES = [
    (None, example("good", "2x2x2-Z").replace("rank: 7", "rank: 8") + "1 0 0 0 | 1 0 0 0 | 1 0 0 0\n"),
    (None, example("good", "2x2x2-Z").replace("rank: 7", "rank: 8") + "1 0 0 0 | 1 0 0 0 | 0 0 0 1\n"),
]


def products_of(text):
    body = text.split("\n\n", 1)[1].strip().split("\n")
    return [[[int(x) for x in part.split()] for part in line.split("|")] for line in body]


def evaluates_correctly(products, rng):
    """A second method: run the scheme on random integer 2 x 2 matrices."""
    for _ in range(8):
        a = [rng.randint(-50, 50) for _ in range(4)]
        b = [rng.randint(-50, 50) for _ in range(4)]
        c = [0] * 4
        for u, v, w in products:
            prod = sum(x * y for x, y in zip(u, a)) * sum(x * y for x, y in zip(v, b))
            for z in range(4):
                c[z] += w[z] * prod
        want = [sum(a[i * 2 + k] * b[k * 2 + j] for k in range(2)) for i in range(2) for j in range(2)]
        if c != want:
            return False
    return True


def render(n, m, p, products, field):
    head = "problem: matmul-rank\nfield: %s\nn: %d\nm: %d\np: %d\nrank: %d\n\n" % (field, n, m, p, len(products))
    return head + "".join(" | ".join(" ".join(map(str, part)) for part in pr) + "\n" for pr in products)


def schoolbook(n, m, p):
    products = []
    for i in range(n):
        for k in range(m):
            for j in range(p):
                u, v, w = [0] * (n * m), [0] * (m * p), [0] * (n * p)
                u[i * m + k] = v[k * p + j] = w[i * p + j] = 1
                products.append([u, v, w])
    return products


def agree(test):
    good = example("good", "2x2x2-Z")
    code, out = test.variant(good.replace("field: Z", "field: GF2").replace("-1", "1"), name="2x2x2-GF2",
                             check=test.with_record([("2x2x2-GF2", "7")]))
    test.assertIn(code, (0, 3), out)
    formats = [(1, 2, 3), (2, 3, 2), (3, 3, 3), (2, 2, 5)]
    check = test.with_record([("%dx%dx%d-Q" % f, "1") for f in formats])
    for n, m, p in formats:
        code, out = test.variant(render(n, m, p, schoolbook(n, m, p), "Q"), name="%dx%dx%d-Q" % (n, m, p), check=check)
        test.assertIn(code, (0, 3), out)
    rng = random.Random(13)
    strassen = products_of(good)
    passes = 0
    for trial in range(60):
        products = [[list(part) for part in pr] for pr in strassen]
        if trial % 4:
            r, part, z = rng.randrange(7), rng.randrange(3), rng.randrange(4)
            products[r][part][z] = rng.choice([-1, 0, 1, 2])
        code, out = test.variant(render(2, 2, 2, products, "Z"))
        expected = evaluates_correctly(products, rng)
        passes += expected
        test.assertEqual(code in (0, 3), expected, out)
    test.assertGreater(passes, 0)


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
            ("calibration", "exact", BEST_IMPROVES, "REACHES"),
            ("calibration", "exact", BEST_MATCHES, "MATCHES"),
            ("calibration", "reported-exact", BEST_IMPROVES, "REACHES"),
            ("calibration", "published", BEST_IMPROVES, "REACHES"),
            ("calibration", "published", BEST_MATCHES, "REACHES"),
            ("example", "exact", BEST_IMPROVES, "REACHES"),
        ):
            with self.subTest((status, best)):
                check = self.with_record([(INSTANCE, best, kind, status)])
                code, out = self.variant(self.good, check=check)
                self.assertEqual(code, 0, out)
                self.assertTrue(out.startswith("PASS %s %s %s %s" % (PROBLEM, INSTANCE, word, best)), out)
                self.assertNotIn("IMPROVES", out)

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
