"""Tests for check.py. Run: python -I -B -m unittest discover -s problems/min-overlap"""

import os
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "check.py")
GOOD = os.path.join(HERE, "examples", "good.txt")
BAD = os.path.join(HERE, "examples", "bad.txt")


def run(path):
    done = subprocess.run(
        [sys.executable, "-I", "-B", CHECK, path], capture_output=True, text=True, timeout=300
    )
    return done.returncode, done.stdout


def naive_value(a, denominator):
    """Direct sum over every grid shift, in fractions, by a separate method."""
    m = len(a)
    h = [Fraction(v, denominator) for v in a]
    width = Fraction(2, m)
    best = Fraction(0)
    for j in range(-m, m + 1):
        value = width * sum((1 - h[i]) * h[i + j] for i in range(m) if 0 <= i + j < m)
        best = max(best, value)
    return best


def render(a, denominator, bound):
    return "problem: min-overlap\nsteps: %d\ndenominator: %d\nbound: %s\n\n%s\n" % (
        len(a),
        denominator,
        bound,
        " ".join(map(str, a)),
    )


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
        self.assertEqual(
            out, "PASS min-overlap steps=20 denominator=10 bound=99/250 ceil9=0.396000000\n"
        )

    def test_known_bad_fails(self):
        code, out = run(BAD)
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("FAIL min-overlap "))

    def test_tampered_variants_are_refused(self):
        heights = "3 3 2 4 5 4 4 8 8 9 9 8 8 4 4 5 4 2 3 3"
        cases = {
            "bound understated": (self.good.replace("99/250", "98/250"), {1, 2}),
            "bound not in lowest terms": (self.good.replace("99/250", "198/500"), {2}),
            "bound as decimal": (self.good.replace("99/250", "0.396"), {2}),
            "mass moved off one cell": (self.good.replace(heights, heights.replace("9 9", "9 8", 1)), {1}),
            "mass moved between cells": (self.good.replace(heights, heights.replace("9 9 8", "9 8 9", 1)), {1}),
            "height above denominator": (self.good.replace(heights, heights.replace("9 9", "11 7", 1)), {2}),
            "denominator changed": (self.good.replace("denominator: 10", "denominator: 20"), {1}),
            "steps changed": (self.good.replace("steps: 20", "steps: 19"), {2}),
            "negative height": (self.good.replace(heights, heights.replace("3 3 2", "3 3 -2", 1)), {2}),
            "wrong problem": (self.good.replace("min-overlap", "ramsey-witnesses"), {2}),
            "extra key": (self.good.replace("bound: 99/250\n", "bound: 99/250\nrecord: yes\n"), {2}),
            "missing key": (self.good.replace("denominator: 10\n", ""), {2}),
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

    def test_agrees_with_direct_sum(self):
        rng = random.Random(23)
        for trial in range(40):
            m = rng.randint(1, 24)
            denominator = rng.choice([2, 4, 6, 10, 1000])
            a = [denominator // 2] * m
            for _ in range(rng.randint(0, 60)):
                i, k = rng.randrange(m), rng.randrange(m)
                step = rng.randint(1, max(1, denominator // 3))
                if a[i] + step <= denominator and a[k] - step >= 0 and i != k:
                    a[i] += step
                    a[k] -= step
            value = naive_value(a, denominator)
            bound = "%d/%d" % (value.numerator, value.denominator)
            code, out = self.variant(render(a, denominator, bound), "r%d.txt" % trial)
            self.assertEqual(code, 0, (a, denominator, out))

    def test_missing_file_is_an_error(self):
        code, _ = run(os.path.join(self.tmp.name, "absent.txt"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
