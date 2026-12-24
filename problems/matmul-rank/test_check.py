"""Tests for check.py. Run: python -I -B -m unittest discover -s problems/matmul-rank"""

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


def products_of(text):
    body = text.split("\n\n", 1)[1].strip().split("\n")
    return [[[int(x) for x in part.split()] for part in line.split("|")] for line in body]


def evaluates_correctly(products, n, m, p, rng, trials=8):
    """A second method: run the algorithm on random integer matrices."""
    for _ in range(trials):
        a = [rng.randint(-50, 50) for _ in range(n * m)]
        b = [rng.randint(-50, 50) for _ in range(m * p)]
        c = [0] * (n * p)
        for u, v, w in products:
            prod = sum(x * y for x, y in zip(u, a)) * sum(x * y for x, y in zip(v, b))
            for z in range(n * p):
                c[z] += w[z] * prod
        want = [sum(a[i * m + k] * b[k * p + j] for k in range(m)) for i in range(n) for j in range(p)]
        if c != want:
            return False
    return True


def render(n, m, p, products, field="Q"):
    head = "problem: matmul-rank\nfield: %s\nn: %d\nm: %d\np: %d\nrank: %d\n\n" % (
        field,
        n,
        m,
        p,
        len(products),
    )
    return head + "".join(
        " | ".join(" ".join(map(str, part)) for part in product) + "\n" for product in products
    )


def standard(n, m, p):
    products = []
    for i in range(n):
        for k in range(m):
            for j in range(p):
                u = [0] * (n * m)
                v = [0] * (m * p)
                w = [0] * (n * p)
                u[i * m + k] = v[k * p + j] = w[i * p + j] = 1
                products.append([u, v, w])
    return products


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
        self.assertEqual(out, "PASS matmul-rank field=Q format=<2,2,2> rank=7 bound=R(<2,2,2>)<=7\n")

    def test_known_bad_fails(self):
        code, out = run(BAD)
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("FAIL matmul-rank "))

    def test_same_algorithm_mod_two_passes(self):
        text = self.good.replace("field: Q", "field: GF2").replace("-1", "1")
        code, out = self.variant(text)
        self.assertEqual(code, 0, out)

    def test_tampered_variants_are_refused(self):
        last = "0 1 0 -1 | 0 0 1 1 | 1 0 0 0\n"
        cases = {
            "product deleted, rank kept": (self.good.replace(last, ""), {1}),
            "product deleted, rank lowered": (
                self.good.replace(last, "").replace("rank: 7", "rank: 6"),
                {1},
            ),
            "coefficient scaled": (self.good.replace(last, last.replace("| 1 0 0 0", "| 2 0 0 0")), {1}),
            "fraction slipped in": (self.good.replace(last, last.replace("| 1 0 0 0", "| 1/2 0 0 0")), {1}),
            "format changed": (self.good.replace("p: 2", "p: 3"), {2}),
            "negative entry over GF2": (self.good.replace("field: Q", "field: GF2"), {2}),
            "unknown field": (self.good.replace("field: Q", "field: R"), {2}),
            "missing bar": (self.good.replace(last, last.replace(" | 1 0 0 0", " 1 0 0 0")), {2}),
            "float entry": (self.good.replace(last, last.replace("| 1 0 0 0", "| 1.0 0 0 0")), {2}),
            "wrong problem": (self.good.replace("matmul-rank", "min-overlap"), {2}),
            "extra key": (self.good.replace("rank: 7\n", "rank: 7\nnew: yes\n"), {2}),
            "missing key": (self.good.replace("m: 2\n", ""), {2}),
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

    def test_standard_algorithm_passes_for_small_formats(self):
        for n, m, p in [(1, 1, 1), (1, 2, 3), (2, 3, 2), (3, 3, 3)]:
            code, out = self.variant(render(n, m, p, standard(n, m, p)), "s%d%d%d.txt" % (n, m, p))
            self.assertEqual(code, 0, out)

    def test_agrees_with_evaluation_on_random_mutations(self):
        rng = random.Random(13)
        strassen = products_of(self.good)
        passes = 0
        for trial in range(60):
            products = [[list(part) for part in product] for product in strassen]
            if trial % 4:
                r, part, z = rng.randrange(7), rng.randrange(3), rng.randrange(4)
                products[r][part][z] = rng.choice([-1, 0, 1, 2])
            code, out = self.variant(render(2, 2, 2, products), "r%d.txt" % trial)
            expected = evaluates_correctly(products, 2, 2, 2, rng)
            passes += expected
            self.assertEqual(code == 0, expected, out)
        self.assertGreater(passes, 0)

    def test_missing_file_is_an_error(self):
        code, _ = run(os.path.join(self.tmp.name, "absent.txt"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
