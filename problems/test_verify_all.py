"""Tests for verify_all.py. Run: python -I -B problems/test_verify_all.py

Each test builds a fake result-branch checkout in a temporary folder and runs
verify_all.py on it as a separate process, the way a person or CI runs it.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
VERIFY = os.path.join(HERE, "verify_all.py")
GOOD = os.path.join(HERE, "vdw-lower-bounds", "examples", "good", "W-2-4.txt")


def run(*args, script=VERIFY):
    done = subprocess.run(
        [sys.executable, "-I", "-B", script] + list(args), capture_output=True, timeout=900
    )
    return done.returncode, done.stdout.decode("latin-1").replace("\r\n", "\n")


class VerifyAllTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.branch = os.path.join(self.tmp.name, "branch")
        self.markers = os.path.join(self.tmp.name, "markers")
        os.makedirs(self.markers)
        with open(GOOD, "rb") as handle:
            self.good = handle.read()

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, rel, data):
        path = os.path.join(self.branch, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(data if isinstance(data, bytes) else data.encode("ascii"))
        return path

    def plant(self, rel):
        """A file that leaves a marker if anything ever executes or imports it."""
        marker = os.path.join(self.markers, rel.replace("/", "_"))
        self.put(rel, "open(%r, 'w').write('ran')\nprint('PASS planted')\n" % marker)

    def test_planted_code_in_the_branch_is_never_executed(self):
        work = "problems/vdw-lower-bounds/work"
        self.put(work + "/W-2-4/results/W-2-4.txt", self.good)
        self.put(work + "/W-2-3/results/W-2-3.txt", "problem: vdw-lower-bounds\n\nnot a colouring\n")
        planted = [
            "sitecustomize.py",
            "usercustomize.py",
            "problems/sitecustomize.py",
            "problems/verify_all.py",
            "problems/vdw-lower-bounds/check.py",
            "problems/vdw-lower-bounds/test_check.py",
            work + "/__init__.py",
            work + "/conftest.py",
            work + "/check.py",
            work + "/sitecustomize.py",
            work + "/W-2-4/results/check.py",
            work + "/W-2-4/results/re.py",
            work + "/W-2-4/results/os.py",
        ]
        for rel in planted:
            self.plant(rel)
        code, out = run(self.branch)
        self.assertEqual(os.listdir(self.markers), [], out)
        self.assertNotIn("planted", out)
        self.assertIn("vdw-lower-bounds W-2-4: PASS vdw-lower-bounds W-2-4 MATCHES 35 (exit 0)", out)
        self.assertIn("vdw-lower-bounds W-2-3: ERROR vdw-lower-bounds", out)
        self.assertNotEqual(code, 0, out)
        code, out = run("--self-test")
        self.assertEqual(os.listdir(self.markers), [], out)

    def test_a_good_branch_passes_and_says_how_many_were_judged(self):
        self.put("problems/vdw-lower-bounds/work/W-2-4/results/W-2-4.txt", self.good)
        self.put("problems/vdw-lower-bounds/work/W-2-4/NOTES.md", "notes")
        code, out = run(self.branch)
        self.assertEqual(code, 0, out)
        self.assertIn("judged 1 of 1: 1 PASS (0 IMPROVES, 1 MATCHES, 0 VALID-BELOW)", out)

    def test_results_in_unexpected_places_fail_the_run(self):
        cases = [
            "problems/vdw-lower-bounds/work/W-2-4/results/deep/W-2-4.txt",
            "problems/vdw-lower-bounds/work/W-2-4/Result/W-2-4.txt",
            "problems/vdw-lower-bounds/work/results/W-2-4.txt",
            "problems/vdw-lower-bounds/work/W-2-9/results/W-2-4.txt",
            "problems/vdw-lower-bounds/work/W-99-9/results/W-99-9.txt",
            "problems/new-problem/work/x/results/x.txt",
        ]
        for rel in cases:
            with self.subTest(rel):
                shutil.rmtree(self.branch, ignore_errors=True)
                self.put(rel, self.good)
                code, out = run(self.branch)
                self.assertNotEqual(code, 0, out)
                self.assertIn("UNEXPECTED", out)

    def test_a_result_whose_name_does_not_match_its_contents_fails(self):
        self.put("problems/vdw-lower-bounds/work/W-2-9/results/W-2-9.txt", self.good)
        code, out = run(self.branch)
        self.assertNotEqual(code, 0, out)
        self.assertIn("ERROR vdw-lower-bounds the file name does not match its contents", out)

    def test_nothing_to_judge_is_not_a_pass(self):
        os.makedirs(os.path.join(self.branch, "problems"))
        code, out = run(self.branch)
        self.assertNotEqual(code, 0, out)
        self.assertIn("judged 0 of 0", out)
        code, out = run(self.branch, "--allow-none")
        self.assertEqual(code, 0, out)

    def test_a_timeout_is_not_judged_never_pass_or_fail(self):
        self.put("problems/vdw-lower-bounds/work/W-2-4/results/W-2-4.txt", self.good)
        code, out = run(self.branch, "--timeout", "0.001")
        self.assertNotEqual(code, 0, out)
        self.assertIn("NOT JUDGED vdw-lower-bounds W-2-4", out)
        self.assertIn("0 PASS", out)

    def test_checker_output_is_escaped(self):
        # A copy of verify_all.py beside a fake problem whose checker prints escape codes.
        root = os.path.join(self.tmp.name, "default", "problems")
        os.makedirs(os.path.join(root, "fake"))
        shutil.copy(VERIFY, root)
        with open(os.path.join(root, "fake", "check.py"), "w") as handle:
            handle.write("print('\\x1b[2K\\x1b[1GPASS fake x MATCHES 1')\n")
        with open(os.path.join(root, "fake", "instances.tsv"), "w") as handle:
            handle.write("instance\tkind\tstatus\tbest\tsource\nx\topen\tbest-known\t1\ttest\n")
        self.put("problems/fake/work/x/results/x.txt", "anything")
        code, out = run(self.branch, script=os.path.join(root, "verify_all.py"))
        self.assertNotIn("\x1b", out)
        self.assertIn("\\x1b[2K", out)

    def test_refuses_to_judge_its_own_checkout(self):
        code, out = run(os.path.dirname(HERE))
        self.assertEqual(code, 2, out)
        self.assertIn("REFUSED", out)

    def test_files_mode_takes_only_well_placed_files(self):
        good = self.put("problems/vdw-lower-bounds/work/W-2-4/results/W-2-4.txt", self.good)
        code, out = run("--files", good)
        self.assertEqual(code, 0, out)
        stray = self.put("elsewhere/W-2-4.txt", self.good)
        code, out = run("--files", stray)
        self.assertNotEqual(code, 0, out)
        self.assertIn("UNEXPECTED", out)


if __name__ == "__main__":
    unittest.main()
