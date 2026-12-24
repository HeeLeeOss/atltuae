"""Tests for check.py. Run: python -I -B -m unittest discover -s problems/covering-arrays"""

import itertools
import os
import random
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "check.py")
GOOD = os.path.join(HERE, "examples", "good.txt")
BAD = os.path.join(HERE, "examples", "bad.txt")


def run(path):
    done = subprocess.run(
        [sys.executable, "-I", "-B", CHECK, path], capture_output=True, text=True, timeout=300
    )
    return done.returncode, done.stdout


def naive_covers(table, strength, symbols):
    factors = len(table[0])
    for chosen in itertools.combinations(range(factors), strength):
        for wanted in itertools.product(range(symbols), repeat=strength):
            if not any(all(row[c] == w for c, w in zip(chosen, wanted)) for row in table):
                return False
    return True


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        with open(GOOD, "rb") as handle:
            self.good = handle.read().decode("ascii")

    def tearDown(self):
        self.tmp.cleanup()

    def variant(self, text, name="v.txt"):
        path = os.path.join(self.tmp.name, name)
        with open(path, "wb") as handle:
            handle.write(text.encode("latin-1"))
        return run(path)

    def test_known_good_passes_with_exact_output(self):
        code, out = run(GOOD)
        self.assertEqual(code, 0)
        self.assertEqual(out, "PASS covering-arrays CA(9;2,4,3) bound=CAN(2,4,3)<=9\n")

    def test_known_bad_fails(self):
        code, out = run(BAD)
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("FAIL covering-arrays "))

    def test_tampered_variants_are_refused(self):
        cases = {
            "row deleted, count kept": (self.good.replace("1 1 2 0\n", ""), {1}),
            "row deleted, count lowered": (
                self.good.replace("1 1 2 0\n", "").replace("rows: 9", "rows: 8"),
                {1},
            ),
            "entry changed": (self.good.replace("2 2 1 0\n", "2 2 1 1\n"), {1}),
            "row duplicated over another": (self.good.replace("2 2 1 0\n", "2 1 0 1\n"), {1}),
            "strength raised": (self.good.replace("strength: 2", "strength: 3"), {1}),
            "factors lowered": (self.good.replace("factors: 4", "factors: 3"), {2}),
            "symbol out of range": (self.good.replace("2 2 1 0\n", "2 2 1 3\n"), {2}),
            "symbols lowered": (self.good.replace("symbols: 3", "symbols: 2"), {1, 2}),
            "double space": (self.good.replace("2 2 1 0\n", "2  2 1 0\n"), {2}),
            "wrong problem": (self.good.replace("covering-arrays", "matmul-rank"), {2}),
            "extra key": (self.good.replace("rows: 9\n", "rows: 9\nnote: best\n"), {2}),
            "missing key": (self.good.replace("symbols: 3\n", ""), {2}),
            "empty file": ("", {2}),
        }
        for name, (text, codes) in cases.items():
            with self.subTest(name):
                self.assertNotEqual(text, self.good)
                code, out = self.variant(text)
                self.assertIn(code, codes, out)
                self.assertFalse(out.startswith("PASS"), out)

    def test_crlf_checkout_still_passes(self):
        code, _ = self.variant(self.good.replace("\n", "\r\n"))
        self.assertEqual(code, 0)

    def test_agrees_with_naive_search(self):
        rng = random.Random(5)
        passes = 0
        for trial in range(60):
            strength = rng.choice([2, 3])
            symbols = rng.choice([2, 3])
            factors = rng.randint(strength, 5)
            rows = rng.randint(symbols**strength, symbols**strength + 8)
            table = [[rng.randrange(symbols) for _ in range(factors)] for _ in range(rows)]
            text = "problem: covering-arrays\nstrength: %d\nfactors: %d\nsymbols: %d\nrows: %d\n\n" % (
                strength,
                factors,
                symbols,
                rows,
            ) + "".join(" ".join(map(str, row)) + "\n" for row in table)
            code, out = self.variant(text, "r%d.txt" % trial)
            expected = naive_covers(table, strength, symbols)
            passes += expected
            self.assertEqual(code == 0, expected, out)
            self.assertIn(code, {0, 1}, out)
        self.assertGreater(passes, 0)

    def test_missing_file_is_an_error(self):
        code, _ = run(os.path.join(self.tmp.name, "absent.txt"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
