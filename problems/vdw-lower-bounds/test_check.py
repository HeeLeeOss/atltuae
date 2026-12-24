"""Tests for check.py. Run: python -I -B -m unittest discover -s problems/vdw-lower-bounds"""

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


def naive_ok(digits, k):
    n = len(digits)
    for d in range(1, n):
        for a in range(n - (k - 1) * d):
            if all(digits[a + j * d] == digits[a] for j in range(k)):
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
        self.assertEqual(
            out, "PASS vdw-lower-bounds colours=2 ap-length=4 n=34 bound=W(2,4)>=35\n"
        )

    def test_known_bad_fails(self):
        code, out = run(BAD)
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("FAIL vdw-lower-bounds "))

    def test_tampered_variants_are_refused(self):
        body = self.good.split("\n\n", 1)[1].strip()
        flipped = ("1" if body[16] == "0" else "0").join([body[:16], body[17:]])
        cases = {
            "one colour flipped": (self.good.replace(body, flipped), {1}),
            "header n raised": (self.good.replace("n: 34", "n: 35"), {2}),
            "header n lowered": (self.good.replace("n: 34", "n: 33"), {2}),
            "colour out of range": (self.good.replace(body, body[:-1] + "2"), {2}),
            "wrong problem": (self.good.replace("vdw-lower-bounds", "sorting-networks"), {2}),
            "extra key": (self.good.replace("n: 34\n", "n: 34\nclaim: solved\n"), {2}),
            "missing key": (self.good.replace("ap-length: 4\n", ""), {2}),
            "repeated key": (self.good.replace("n: 34\n", "n: 34\nn: 34\n"), {2}),
            "length lowered": (self.good.replace("ap-length: 4", "ap-length: 3"), {1}),
            "leading zero": (self.good.replace("n: 34", "n: 034"), {2}),
            "non-ascii": (self.good.replace("n: 34", "n: 3\u00b4"), {2}),
            "no blank line": (self.good.replace("\n\n", "\n"), {2}),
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
        rng = random.Random(7)
        for trial in range(60):
            k = rng.choice([3, 4])
            n = rng.randint(5, 30)
            digits = "".join(rng.choice("01") for _ in range(n))
            text = "problem: vdw-lower-bounds\ncolours: 2\nap-length: %d\nn: %d\n\n%s\n" % (
                k,
                n,
                digits,
            )
            code, out = self.variant(text, "r%d.txt" % trial)
            self.assertEqual(code == 0, naive_ok(digits, k), (digits, k, out))

    def test_missing_file_is_an_error(self):
        code, out = run(os.path.join(self.tmp.name, "absent.txt"))
        self.assertEqual(code, 2)
        self.assertTrue(out.startswith("ERROR"))


if __name__ == "__main__":
    unittest.main()
