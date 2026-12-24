"""Tests for check.py. Run: python -I -B -m unittest discover -s problems/ramsey-witnesses"""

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


def graph6(n, edges):
    """An encoder written separately from the checker's decoder."""
    bits = [1 if (i, j) in edges else 0 for j in range(1, n) for i in range(j)]
    bits += [0] * (-len(bits) % 6)
    out = chr(n + 63)
    for k in range(0, len(bits), 6):
        out += chr(int("".join(map(str, bits[k : k + 6])), 2) + 63)
    return out


def naive_witness(n, edges, s, t):
    for group in itertools.combinations(range(n), s):
        if all((i, j) in edges for i, j in itertools.combinations(group, 2)):
            return False
    for group in itertools.combinations(range(n), t):
        if not any((i, j) in edges for i, j in itertools.combinations(group, 2)):
            return False
    return True


def render(n, edges, s, t):
    return "problem: ramsey-witnesses\ns: %d\nt: %d\nvertices: %d\n\n%s\n" % (s, t, n, graph6(n, edges))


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
        self.assertEqual(out, "PASS ramsey-witnesses s=4 t=4 vertices=17 bound=R(4,4)>=18\n")

    def test_known_bad_fails(self):
        code, out = run(BAD)
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("FAIL ramsey-witnesses "))

    def test_five_cycle_is_the_standard_graph6_string(self):
        cycle = {(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)}
        self.assertEqual(graph6(5, cycle), "Dhc")
        code, out = self.variant(render(5, cycle, 3, 3))
        self.assertEqual(out, "PASS ramsey-witnesses s=3 t=3 vertices=5 bound=R(3,3)>=6\n")
        self.assertEqual(code, 0)

    def test_tampered_variants_are_refused(self):
        graph = self.good.split("\n\n", 1)[1].strip()
        flipped = graph[:5] + chr(ord(graph[5]) ^ 1) + graph[6:]
        cases = {
            "one edge flipped": (self.good.replace(graph, flipped), {1}),
            "s lowered": (self.good.replace("s: 4", "s: 3"), {1}),
            "t lowered": (self.good.replace("t: 4", "t: 3"), {1}),
            "vertices raised": (self.good.replace("vertices: 17", "vertices: 18"), {1}),
            "truncated graph": (self.good.replace(graph, graph[:-1]), {2}),
            "padding bit set": (self.good.replace(graph, graph[:-1] + chr(((ord(graph[-1]) - 63) | 1) + 63)), {2}),
            "second graph": (self.good.replace(graph, graph + "\n" + graph), {2}),
            "graph6 header": (self.good.replace(graph, ">>graph6<<" + graph), {2}),
            "wrong problem": (self.good.replace("ramsey-witnesses", "vdw-lower-bounds"), {2}),
            "extra key": (self.good.replace("vertices: 17\n", "vertices: 17\nsource: me\n"), {2}),
            "missing key": (self.good.replace("t: 4\n", ""), {2}),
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

    def test_agrees_with_brute_force(self):
        rng = random.Random(17)
        passes = 0
        for trial in range(60):
            n = rng.randint(4, 9)
            density = rng.random()
            edges = {(i, j) for j in range(n) for i in range(j) if rng.random() < density}
            s, t = rng.randint(3, 4), rng.randint(3, 4)
            code, out = self.variant(render(n, edges, s, t), "r%d.txt" % trial)
            expected = naive_witness(n, edges, s, t)
            passes += expected
            self.assertEqual(code == 0, expected, out)
            self.assertIn(code, {0, 1}, out)
        self.assertGreater(passes, 0)

    def test_missing_file_is_an_error(self):
        code, _ = run(os.path.join(self.tmp.name, "absent.txt"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
