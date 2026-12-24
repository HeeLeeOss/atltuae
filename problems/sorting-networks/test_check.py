"""Tests for check.py. Run: python -I -B -m unittest discover -s problems/sorting-networks"""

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


def naive_sorts(channels, comparators):
    for bits in itertools.product((0, 1), repeat=channels):
        values = list(bits)
        for i, j in comparators:
            if values[i] > values[j]:
                values[i], values[j] = values[j], values[i]
        if values != sorted(values):
            return False
    return True


def naive_depth(channels, comparators):
    layer = [0] * channels
    for i, j in comparators:
        layer[i] = layer[j] = max(layer[i], layer[j]) + 1
    return max(layer) if comparators else 0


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
        self.assertEqual(out, "PASS sorting-networks channels=8 size=19 depth=6\n")

    def test_known_bad_fails(self):
        code, out = run(BAD)
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("FAIL sorting-networks "))

    def test_tampered_variants_are_refused(self):
        cases = {
            "comparator removed, size kept": (self.good.replace(" 5,6\n", "\n", 1), {1}),
            "size understated": (self.good.replace("size: 19", "size: 18"), {1}),
            "depth understated": (self.good.replace("depth: 6", "depth: 5"), {1}),
            "comparator reversed": (self.good.replace("0,1 ", "1,0 ", 1), {2}),
            "channel out of range": (self.good.replace("3,4 5,6\n", "3,4 5,8\n"), {2}),
            "channels lowered": (self.good.replace("channels: 8", "channels: 7"), {2}),
            "comparator replaced": (self.good.replace("1,2 4,5", "1,3 4,5"), {1}),
            "wrong problem": (self.good.replace("sorting-networks", "covering-arrays"), {2}),
            "extra key": (self.good.replace("depth: 6\n", "depth: 6\nstatus: solved\n"), {2}),
            "missing key": (self.good.replace("depth: 6\n", ""), {2}),
            "junk token": (self.good.replace("3,4 5,6\n", "3,4 5,6 x\n"), {2}),
            "too many channels": (self.good.replace("channels: 8", "channels: 25"), {2}),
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

    def test_agrees_with_naive_simulation(self):
        rng = random.Random(11)
        passes = 0
        for trial in range(80):
            channels = rng.randint(2, 6)
            comparators = []
            for _ in range(rng.randint(1, 16)):
                i = rng.randrange(channels - 1)
                comparators.append((i, rng.randrange(i + 1, channels)))
            text = "problem: sorting-networks\nchannels: %d\nsize: %d\ndepth: %d\n\n%s\n" % (
                channels,
                len(comparators),
                naive_depth(channels, comparators),
                " ".join("%d,%d" % c for c in comparators),
            )
            code, out = self.variant(text, "r%d.txt" % trial)
            expected = naive_sorts(channels, comparators)
            passes += expected
            self.assertEqual(code == 0, expected, (comparators, out))
            self.assertIn(code, {0, 1}, out)
        self.assertGreater(passes, 0)

    def test_missing_file_is_an_error(self):
        code, out = run(os.path.join(self.tmp.name, "absent.txt"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
