"""Tests for check.py. Run: python -I -B problems/erdos-schutte-tournaments/test_check.py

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
PROBLEM = "erdos-schutte-tournaments"


def run(check, path):
    done = subprocess.run(
        [sys.executable, "-I", "-B", check, path], capture_output=True, timeout=300, cwd=os.path.dirname(path)
    )
    return done.returncode, done.stdout.decode("ascii", "replace").replace("\r\n", "\n")


def example(kind, name):
    with open(os.path.join(HERE, "examples", kind, name + ".txt"), encoding="ascii") as handle:
        return handle.read()


import itertools

INSTANCE = "T-2"
GOOD_LINE = "PASS erdos-schutte-tournaments T-2 MATCHES 7"
BEST_IMPROVES, BEST_MATCHES, BEST_BELOW = "8", "7", "6"
OTHER_NAME = "T-3"
EXTRA_ROWS = []


def render(k, rows):
    return "problem: erdos-schutte-tournaments\nk: %d\nvertices: %d\n\n%s\n" % (k, len(rows), "\n".join(rows))


def tampered(good):
    rows = good.split("\n\n", 1)[1].strip().split("\n")
    flipped = [list(r) for r in rows]
    flipped[2][3], flipped[3][2] = flipped[3][2], flipped[2][3]
    both = [list(r) for r in rows]
    both[0][3] = "1"
    loop = [list(r) for r in rows]
    loop[4][4] = "1"
    text = lambda grid: "\n".join("".join(r) for r in grid)
    body = "\n".join(rows)
    return {
        "one game reversed": (good.replace(body, text(flipped)), {1}),
        "a pair that played twice": (good.replace(body, text(both)), {2}),
        "a vertex that beats itself": (good.replace(body, text(loop)), {2}),
        "a row dropped": (good.replace(body, "\n".join(rows[:-1])), {2}),
        "a column dropped": (good.replace(body, "\n".join(r[:-1] for r in rows)), {2}),
        "vertices raised": (good.replace("vertices: 7", "vertices: 8"), {2}),
        "k changed, name kept": (good.replace("k: 2", "k: 3"), {2}),
        "a digit two": (good.replace(body, body.replace("1", "2", 1)), {2}),
        "spaces between entries": (good.replace(body, "\n".join(" ".join(r) for r in rows)), {2}),
        "wrong problem": (good.replace("erdos-schutte-tournaments", "vdw-lower-bounds"), {2}),
        "extra key": (good.replace("vertices: 7\n", "vertices: 7\nsource: me\n"), {2}),
        "missing key": (good.replace("k: 2\n", ""), {2}),
        "empty file": ("", {2}),
    }


# The 3-cycle has property S_1 but not S_2 (vertices 0 and 1 have no common beater): only the search rejects it.
VERDICT_CASES = [
    ("T-2", render(2, ["010", "001", "100"])),
]


def naive_valid(rows, k):
    n = len(rows)
    for group in itertools.combinations(range(n), k):
        if not any(all(rows[v][s] == "1" for s in group) for v in range(n)):
            return False
    return True


def random_tournament(rng, n):
    grid = [["0"] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < 0.5:
                grid[i][j] = "1"
            else:
                grid[j][i] = "1"
    return ["".join(r) for r in grid]


def agree(test):
    check = test.with_record([("T-%d" % k, "100") for k in (1, 2, 3)])
    code, out = test.variant(render(1, ["010", "001", "100"]), name="T-1", check=check)
    test.assertEqual((code, out), (0, "PASS erdos-schutte-tournaments T-1 IMPROVES 100 -> 3\n"))
    rng = random.Random(902)
    passes = fails = 0
    for _ in range(60):
        k = rng.randint(1, 3)
        n = rng.randint(k + 1, 11)
        rows = random_tournament(rng, n)
        code, out = test.variant(render(k, rows), name="T-%d" % k, check=check)
        expected = naive_valid(rows, k)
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
