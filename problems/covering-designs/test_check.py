"""Tests for check.py. Run: python -I -B problems/covering-designs/test_check.py

Every test runs the checker as a separate process, the way a person runs it.
Tests that need another record copy check.py into a temporary folder with
their own instances.tsv; the real record is never changed.
"""

import base64
import itertools
import os
import random
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "check.py")
RECORD = os.path.join(HERE, "instances.tsv")
PROBLEM = "covering-designs"


def run(check, path):
    done = subprocess.run(
        [sys.executable, "-I", "-B", check, path], capture_output=True, timeout=300, cwd=os.path.dirname(path)
    )
    return done.returncode, done.stdout.decode("ascii", "replace").replace("\r\n", "\n")


def example(kind, name):
    with open(os.path.join(HERE, "examples", kind, name + ".txt"), encoding="ascii") as handle:
        return handle.read()


INSTANCE = "C-7-3-2"
GOOD_LINE = "PASS covering-designs C-7-3-2 MATCHES 7"
BEST_IMPROVES, BEST_MATCHES, BEST_BELOW = "8", "7", "6"
OTHER_NAME = "C-9-5-3"
EXTRA_ROWS = []


def result(points, size, strength, blocks):
    return "problem: covering-designs\npoints: %d\nblock-size: %d\nstrength: %d\nblocks: %d\n\n" % (
        points,
        size,
        strength,
        len(blocks),
    ) + "".join(" ".join(map(str, block)) + "\n" for block in blocks)


def blocks_of(text):
    return [tuple(map(int, line.split())) for line in text.split("\n\n", 1)[1].split("\n") if line]


def tampered(good):
    return {
        "block deleted, count kept": (good.replace("4 5 7\n", ""), {2}),
        "block deleted, count lowered": (good.replace("4 5 7\n", "").replace("blocks: 7", "blocks: 6"), {1}),
        "block repeated over another": (good.replace("4 5 7\n", "3 4 6\n"), {1}),
        "strength raised, name kept": (good.replace("strength: 2", "strength: 3"), {2}),
        "points raised, name kept": (good.replace("points: 7", "points: 8"), {2}),
        "point out of range": (good.replace("4 5 7\n", "4 5 8\n"), {2}),
        "point zero": (good.replace("1 2 4\n", "0 2 4\n"), {2}),
        "point repeated in a block": (good.replace("4 5 7\n", "4 4 7\n"), {2}),
        "block out of order": (good.replace("4 5 7\n", "4 7 5\n"), {2}),
        "block with a point too many": (good.replace("4 5 7\n", "4 5 6 7\n"), {2}),
        "double space": (good.replace("4 5 7\n", "4  5 7\n"), {2}),
        "wrong problem": (good.replace("covering-designs", "covering-arrays"), {2}),
        "extra key": (good.replace("blocks: 7\n", "blocks: 7\nnote: best\n"), {2}),
        "missing key": (good.replace("points: 7\n", ""), {2}),
        "empty file": ("", {2}),
    }


NEAR_MISSES = 80


def near_misses(good):
    """Every design with one point of one block replaced: none of them covers all pairs."""
    blocks = blocks_of(good)
    for at, block in enumerate(blocks):
        for old in block:
            for new in range(1, 8):
                if new not in block:
                    changed = tuple(sorted(set(block) - {old} | {new}))
                    design = blocks[:at] + [changed] + blocks[at + 1 :]
                    yield result(7, 3, 2, design), naive_covers(7, 2, design)


def oversized(good):
    return {
        "points past the limit": good.replace("points: 7", "points: 100"),
        "blocks past the limit": good.replace("blocks: 7", "blocks: 100001"),
        "a number of 400 digits": good.replace("blocks: 7", "blocks: " + "9" * 400),
    }


VERDICT_CASES = [(None, example("bad", "C-7-3-2"))]


def naive_covers(points, strength, blocks):
    for wanted in itertools.combinations(range(1, points + 1), strength):
        if not any(all(point in block for point in wanted) for block in blocks):
            return False
    return True


def agree(test):
    shapes = [(5, 3, 2), (6, 4, 2), (6, 4, 3), (7, 5, 3)]
    check = test.with_record([("C-%d-%d-%d" % shape, "1") for shape in shapes])
    rng = random.Random(5)
    found = {True: 0, False: 0}
    while min(found.values()) < 25:
        points, size, strength = rng.choice(shapes)
        every = list(itertools.combinations(range(1, points + 1), size))
        blocks = [rng.choice(every) for _ in range(rng.randint(1, 20))]
        expected = naive_covers(points, strength, blocks)
        if found[expected] >= 40:
            continue
        found[expected] += 1
        name = "C-%d-%d-%d" % (points, size, strength)
        code, out = test.variant(result(points, size, strength, blocks), name=name, check=check)
        test.assertEqual(code in (0, 3), expected, out)
        test.assertIn(code, {0, 1, 3}, out)

    # A shape whose list of sets is too long is refused before it is listed.
    huge = test.with_record([("C-99-25-8", "1")])
    code, out = test.variant(result(99, 25, 8, [tuple(range(1, 26))]), name="C-99-25-8", check=huge)
    test.assertEqual(code, 2, out)
    test.assertIn("limits", out)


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

    def test_hostile_files_kept_as_regression_cases(self):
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

    def test_every_one_element_change_that_breaks_the_claim_fails(self):
        broken = 0
        for text, holds in near_misses(self.good):
            code, out = self.variant(text)
            self.assertNotEqual(text, self.good)
            self.assertEqual(code in (0, 3), holds, out)
            broken += code == 1
        self.assertGreaterEqual(broken, NEAR_MISSES)

    def test_oversized_input_is_an_error(self):
        big = self.good + "\n" * (8 * 1024 * 1024)
        for name, text in {"file past 8 MiB": big, **oversized(self.good)}.items():
            with self.subTest(name):
                self.assertNotEqual(text, self.good)
                code, out = self.variant(text)
                self.assertEqual(code, 2, out)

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
