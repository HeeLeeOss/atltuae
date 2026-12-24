"""Tests for verify_all.py. Run: python -I -B problems/test_verify_all.py

A small repository holding a copy of problems/ stands in for `origin`. Each
test clones it twice, as the default branch's checkout and as a result
branch's, and runs verify_all.py as a separate process, the way a person or CI
runs it. In the copy the vdw-lower-bounds example W-2-4 is a calibration
instance, so its shipped colouring can stand in for a result. Needs git.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
VDW = "problems/vdw-lower-bounds"
RESULT = VDW + "/work/W-2-4/results/W-2-4.txt"
NOTES = VDW + "/work/W-2-4/NOTES.md"
RECORD = VDW + "/instances.tsv"
ROW = "W-2-4\tcalibration\texact\t35\t"


def run(script, *args, **options):
    done = subprocess.run([sys.executable, "-I", "-B", script] + list(args), capture_output=True, timeout=900, **options)
    return done.returncode, (done.stdout + done.stderr).decode("latin-1").replace("\r\n", "\n")


def git(where, *args):
    names = ["-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false"]
    done = subprocess.run(["git", "-C", where] + names + list(args), capture_output=True, text=True, timeout=120)
    if done.returncode:
        raise AssertionError(done.stderr)
    return done.stdout.strip()


def put(root, rel, data):
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data if isinstance(data, bytes) else data.encode("ascii"))
    return path


def read(root, rel):
    with open(os.path.join(root, *rel.split("/")), "rb") as handle:
        return handle.read()


def commit(root, message="change"):
    git(root, "add", "-A", "-f")
    git(root, "commit", "-q", "-m", message)


def link_folder(link, target):
    """A junction on Windows (no privilege needed), a symbolic link elsewhere."""
    if os.name == "nt":
        import _winapi

        _winapi.CreateJunction(target, link)
    else:
        os.symlink(target, link)


class VerifyAllTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.origin = os.path.join(cls.shared.name, "origin")
        shutil.copytree(
            HERE, os.path.join(cls.origin, "problems"), ignore=shutil.ignore_patterns("work", "__pycache__", "*.pyc")
        )
        record = read(cls.origin, RECORD).decode("ascii").replace("\r\n", "\n")
        changed = record.replace("W-2-4\texample\texact\t35\t", ROW)
        assert changed != record
        put(cls.origin, RECORD, changed)
        put(cls.origin, "README.md", "readme\n")
        git(cls.shared.name, "init", "-q", "-b", "main", cls.origin)
        commit(cls.origin, "base")
        cls.good = read(HERE, "vdw-lower-bounds/examples/good/W-2-4.txt")

    @classmethod
    def tearDownClass(cls):
        cls.shared.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.default = self.clone("default")
        self.branch = self.clone("branch")
        self.script = os.path.join(self.default, "problems", "verify_all.py")

    def tearDown(self):
        self.tmp.cleanup()

    def clone(self, name, origin=None):
        path = os.path.join(self.tmp.name, name)
        git(self.tmp.name, "clone", "-q", origin or self.origin, path)
        return path

    def judge(self, *args):
        return run(self.script, *(args or (self.branch,)))

    def tamper(self, root):
        """Lower the value to beat for W-2-4 from 35 to 5, as an open instance."""
        text = read(root, RECORD).decode("ascii")
        self.assertIn(ROW, text)
        put(root, RECORD, text.replace(ROW, "W-2-4\topen\tbest-known\t5\t"))

    def refused(self, code, out):
        self.assertEqual(code, 2, out)
        self.assertIn("REFUSED", out)
        self.assertNotIn("PASS", out)
        self.assertNotIn("IMPROVES", out)

    # Which checkout supplies the checkers

    def test_says_first_which_checkouts_and_commits_are_used(self):
        put(self.branch, RESULT, self.good)
        commit(self.branch)
        code, out = self.judge()
        self.assertEqual(code, 0, out)
        lines = out.split("\n")
        base = git(self.default, "rev-parse", "HEAD")
        self.assertTrue(lines[0].startswith("checkers and records from: "), out)
        self.assertIn(base, lines[0])
        self.assertTrue(lines[1].startswith("results from: "), out)
        self.assertIn(git(self.branch, "rev-parse", "HEAD"), lines[1])
        self.assertIn("identical to origin/main at commit " + base, lines[2])

    def test_tampered_threshold_with_files_from_the_branchs_own_copy_is_refused(self):
        self.tamper(self.branch)
        path = put(self.branch, RESULT, self.good)
        own = os.path.join(self.branch, "problems", "verify_all.py")
        for committed in (False, True):
            with self.subTest(committed=committed):
                if committed:
                    commit(self.branch)
                self.refused(*run(own, "--files", path))
                elsewhere = put(os.path.join(self.tmp.name, "loose"), RESULT, self.good)
                code, out = run(own, "--files", elsewhere)
                self.refused(code, out)
                self.assertIn("instances.tsv", out)

    def test_tampered_threshold_with_folder_mode_run_backwards_is_refused(self):
        self.tamper(self.branch)
        commit(self.branch)
        put(self.default, RESULT, self.good)
        code, out = run(os.path.join(self.branch, "problems", "verify_all.py"), self.default)
        self.refused(code, out)
        self.assertIn("instances.tsv", out)

    def test_tampered_threshold_does_not_count_when_run_the_right_way_round(self):
        self.tamper(self.branch)
        path = put(self.branch, RESULT, self.good)
        for args in ((self.branch,), ("--files", path)):
            code, out = self.judge(*args)
            self.assertEqual(code, 0, out)
            self.assertIn("PASS vdw-lower-bounds W-2-4 MATCHES 35", out)

    def test_a_changed_checker_tree_is_refused_even_if_git_is_told_to_ignore_it(self):
        put(self.branch, RESULT, self.good)
        check = read(self.default, VDW + "/check.py")

        def hide():
            self.tamper(self.default)
            git(self.default, "update-index", "--assume-unchanged", RECORD)

        cases = {
            "changed checker": lambda: put(self.default, VDW + "/check.py", check + b"\n# x\n"),
            "extra file": lambda: put(self.default, "problems/new/check.py", "x = 1\n"),
            "missing file": lambda: os.remove(os.path.join(self.default, *RECORD.split("/"))),
            "changed verify_all": lambda: put(
                self.default, "problems/verify_all.py", read(self.default, "problems/verify_all.py") + b"\n"
            ),
            "hidden change": hide,
        }
        for name, change in cases.items():
            with self.subTest(name):
                change()
                self.refused(*self.judge())
                git(self.default, "update-index", "--no-assume-unchanged", RECORD)
                git(self.default, "checkout", "-q", "--", ".")
                git(self.default, "clean", "-fdq")
        self.assertEqual(self.judge()[0], 0)

    def test_refuses_when_it_cannot_tell(self):
        put(self.branch, RESULT, self.good)
        with self.subTest("no git on the path"):
            env = dict(os.environ, PATH=self.tmp.name)
            self.refused(*run(self.script, self.branch, env=env))
        with self.subTest("no origin/main"):
            git(self.default, "update-ref", "-d", "refs/remotes/origin/main")
            self.refused(*self.judge())
        with self.subTest("a tag named origin/main is not enough"):
            git(self.default, "tag", "origin/main")
            self.refused(*self.judge())
        with self.subTest("not a repository"):
            loose = os.path.join(self.tmp.name, "copy")
            shutil.copytree(os.path.join(self.default, "problems"), os.path.join(loose, "problems"))
            self.refused(*run(os.path.join(loose, "problems", "verify_all.py"), self.branch))

    def test_refuses_to_judge_its_own_checkout(self):
        path = put(self.default, RESULT, self.good)
        for args in ((self.default,), (os.path.join(self.default, "problems"),), (self.tmp.name,), ("--files", path)):
            with self.subTest(args):
                self.refused(*self.judge(*args))

    # Nothing from the result branch runs

    def test_planted_code_in_the_branch_is_never_executed(self):
        markers = os.path.join(self.tmp.name, "markers")
        os.makedirs(markers)
        work = VDW + "/work"
        put(self.branch, RESULT, self.good)
        put(self.branch, work + "/W-2-3/results/W-2-3.txt", "problem: vdw-lower-bounds\n\nnot a colouring\n")
        planted = [
            "sitecustomize.py",
            "usercustomize.py",
            "problems/sitecustomize.py",
            "problems/verify_all.py",
            "problems/make_tasks.py",
            VDW + "/check.py",
            VDW + "/test_check.py",
            work + "/__init__.py",
            work + "/conftest.py",
            work + "/check.py",
            work + "/sitecustomize.py",
            work + "/W-2-4/results/check.py",
            work + "/W-2-4/results/re.py",
            work + "/W-2-4/results/os.py",
        ]
        for rel in planted:
            marker = os.path.join(markers, rel.replace("/", "_"))
            put(self.branch, rel, "open(%r, 'w').write('ran')\nprint('PASS planted')\n" % marker)
        code, out = self.judge()
        self.assertEqual(os.listdir(markers), [], out)
        self.assertNotIn("PASS planted", out)
        self.assertIn("vdw-lower-bounds W-2-4: PASS vdw-lower-bounds W-2-4 MATCHES 35 (exit 0)", out)
        self.assertIn("vdw-lower-bounds W-2-3: ERROR vdw-lower-bounds", out)
        self.assertEqual(code, 1, out)
        commit(self.branch)
        code, out = self.judge(self.branch, "--pull-request")
        self.assertEqual(os.listdir(markers), [], out)
        self.assertEqual(code, 1, out)

    # Verdicts

    def test_a_good_branch_passes_and_says_how_many_were_judged(self):
        put(self.branch, RESULT, self.good)
        put(self.branch, NOTES, "notes")
        put(self.branch, VDW + "/work/W-2-4/search/find.py", "x = 1\n")
        put(self.branch, VDW + "/work/W-2-4/state/best.txt", "1")
        code, out = self.judge()
        self.assertEqual(code, 0, out)
        self.assertIn("judged 1 of 1: 1 PASS (0 IMPROVES, 1 MATCHES, 0 REACHES), 0 VALID-BELOW", out)

    def test_valid_below_is_not_accepted(self):
        short = "problem: vdw-lower-bounds\ncolours: 2\nap-length: 4\nn: 1\n\n0\n"
        put(self.branch, RESULT, short)
        code, out = self.judge()
        self.assertEqual(code, 3, out)
        self.assertIn("0 PASS", out)
        self.assertIn("1 VALID-BELOW", out)
        self.assertIn("not a pass", out)

    def test_results_in_unexpected_places_fail_the_run(self):
        cases = [
            VDW + "/work/W-2-4/results/deep/W-2-4.txt",
            VDW + "/work/W-2-4/Result/W-2-4.txt",
            VDW + "/work/results/W-2-4.txt",
            VDW + "/work/W-2-9/results/W-2-4.txt",
            VDW + "/work/W-99-9/results/W-99-9.txt",
            VDW + "/work/W-2-8/W-2-8.txt",
            VDW + "/work/W-2-8/best.dat",
            VDW + "/work/W-2-8.txt",
            VDW + "/work/W-2-8/search/results.txt",
            VDW + "/Work/W-2-8/notes.txt",
            VDW + "/W-2-8.txt",
            "problems/W-2-8.txt",
            "problems/new-problem/work/x/results/x.txt",
            "problems/sorting-networks/work/size-8/results/size-8.txt",
        ]
        for number, rel in enumerate(cases):
            with self.subTest(rel):
                branch = os.path.join(self.tmp.name, "b%d" % number)
                put(branch, rel, self.good)
                code, out = self.judge(branch)
                self.assertEqual(code, 1, out)
                self.assertIn("UNEXPECTED", out)
                self.assertIn("judged 0 of 0", out)

    def test_a_result_whose_name_does_not_match_its_contents_fails(self):
        put(self.branch, VDW + "/work/W-2-9/results/W-2-9.txt", self.good)
        code, out = self.judge()
        self.assertEqual(code, 1, out)
        self.assertIn("ERROR vdw-lower-bounds the file name does not match its contents", out)

    def test_nothing_to_judge_is_not_a_pass(self):
        code, out = self.judge()
        self.assertEqual(code, 1, out)
        self.assertIn("nothing was judged", out)

    def test_a_timeout_is_not_judged_never_pass_or_fail(self):
        put(self.branch, RESULT, self.good)
        code, out = self.judge(self.branch, "--timeout", "0.001")
        self.assertEqual(code, 1, out)
        self.assertIn("NOT JUDGED vdw-lower-bounds W-2-4", out)
        self.assertIn("0 PASS", out)

    def test_checker_output_is_escaped(self):
        origin = os.path.join(self.tmp.name, "fake-origin")
        put(origin, "problems/verify_all.py", read(self.default, "problems/verify_all.py"))
        put(origin, "problems/fake/check.py", "print('\\x1b[2K\\x1b[1GPASS fake x MATCHES 1')\n")
        put(origin, "problems/fake/instances.tsv", "instance\tkind\tstatus\tbest\tsource\nx\topen\tbest-known\t1\ttest\n")
        git(self.tmp.name, "init", "-q", "-b", "main", origin)
        commit(origin)
        default = self.clone("fake-default", origin)
        put(self.branch, "problems/fake/work/x/results/x.txt", "anything")
        code, out = run(os.path.join(default, "problems", "verify_all.py"), self.branch)
        self.assertEqual(code, 1, out)
        self.assertNotIn("\x1b", out)
        self.assertIn("\\x1b[2K", out)

    def test_files_mode_takes_only_well_placed_files(self):
        good = put(self.branch, RESULT, self.good)
        code, out = self.judge("--files", good)
        self.assertEqual(code, 0, out)
        code, out = self.judge("--files", put(self.branch, "elsewhere/W-2-4.txt", self.good))
        self.assertEqual(code, 1, out)
        self.assertIn("UNEXPECTED", out)

    def test_linked_folders_are_refused(self):
        real = os.path.join(self.tmp.name, "real")
        path = put(real, RESULT, self.good)
        linked = os.path.join(self.tmp.name, "linked")
        os.makedirs(linked)
        link_folder(os.path.join(linked, "problems"), os.path.join(real, "problems"))
        self.assertEqual(self.judge("--files", path)[0], 0)
        self.refused(*self.judge(linked))
        code, out = self.judge("--files", os.path.join(linked, *RESULT.split("/")))
        self.assertEqual(code, 1, out)
        self.assertIn("UNEXPECTED", out)
        inner = os.path.join(self.tmp.name, "inner")
        os.makedirs(os.path.join(inner, *VDW.split("/")))
        link_folder(os.path.join(inner, *(VDW + "/work").split("/")), os.path.join(real, *(VDW + "/work").split("/")))
        code, out = self.judge(inner)
        self.assertEqual(code, 1, out)
        self.assertIn("UNEXPECTED", out)

    # Pull requests

    def pull(self, changes, remove=()):
        for rel, data in changes.items():
            put(self.branch, rel, data)
        for rel in remove:
            os.remove(os.path.join(self.branch, *rel.split("/")))
        commit(self.branch)
        return self.judge(self.branch, "--pull-request")

    def test_pull_request_with_a_result_is_judged(self):
        code, out = self.pull({RESULT: self.good, NOTES: "notes"})
        self.assertEqual(code, 0, out)
        self.assertIn("MATCHES 35", out)
        self.assertIn("judged 1 of 1", out)

    def test_pull_request_that_also_changes_anything_else_fails(self):
        self.tamper(self.branch)
        cases = {
            RECORD: read(self.branch, RECORD),
            VDW + "/check.py": "print('PASS')\n",
            "problems/verify_all.py": "print('PASS')\n",
            ".github/workflows/problems.yml": "on: push\n",
            "README.md": "changed\n",
            "tasks/atltuae-batch-x.json": "{}\n",
        }
        git(self.branch, "checkout", "-q", "--", ".")
        for number, (rel, data) in enumerate(cases.items()):
            for work in (RESULT, NOTES):
                with self.subTest((rel, work)):
                    git(self.branch, "checkout", "-q", "-B", "case%d%s" % (number, work[-3:]), "refs/remotes/origin/main")
                    code, out = self.pull({rel: data, work: self.good})
                    self.assertEqual(code, 1, out)
                    self.assertIn("FAILED: a results pull request may change only", out)
                    self.assertIn(rel, out)

    def test_pull_request_that_moves_a_checker_into_work_fails(self):
        git(self.branch, "mv", VDW + "/check.py", VDW + "/moved.py")
        os.makedirs(os.path.join(self.branch, *(VDW + "/work/W-2-4/search").split("/")))
        git(self.branch, "mv", VDW + "/moved.py", VDW + "/work/W-2-4/search/check.py")
        commit(self.branch)
        code, out = self.judge(self.branch, "--pull-request")
        self.assertEqual(code, 1, out)
        self.assertIn(VDW + "/check.py", out)

    def test_pull_request_with_only_misplaced_results_fails(self):
        code, out = self.pull({VDW + "/work/W-2-8/W-2-8.txt": self.good})
        self.assertEqual(code, 1, out)
        self.assertIn("UNEXPECTED", out)

    def test_pull_request_that_deletes_a_result_fails(self):
        origin = os.path.join(self.tmp.name, "origin2")
        git(self.tmp.name, "clone", "-q", self.origin, origin)
        put(origin, RESULT, self.good)
        commit(origin)
        self.default, self.branch = self.clone("default2", origin), self.clone("branch2", origin)
        self.script = os.path.join(self.default, "problems", "verify_all.py")
        code, out = self.pull({NOTES: "notes"}, remove=[RESULT])
        self.assertEqual(code, 1, out)
        self.assertIn("deleted", out)

    def test_pull_request_judges_only_the_results_it_changes(self):
        origin = os.path.join(self.tmp.name, "origin3")
        git(self.tmp.name, "clone", "-q", self.origin, origin)
        put(origin, VDW + "/work/W-2-9/results/W-2-9.txt", "merged earlier\n")
        commit(origin)
        self.default, self.branch = self.clone("default3", origin), self.clone("branch3", origin)
        self.script = os.path.join(self.default, "problems", "verify_all.py")
        code, out = self.pull({RESULT: self.good})
        self.assertEqual(code, 0, out)
        self.assertIn("judged 1 of 1", out)

    def test_pull_request_with_notes_only_says_nothing_was_judged(self):
        code, out = self.pull({NOTES: "tried, no result"})
        self.assertEqual(code, 0, out)
        self.assertIn("NOTHING WAS JUDGED", out)
        self.assertNotIn("PASS", out)

    def test_pull_request_without_work_files_is_not_a_results_pull_request(self):
        self.tamper(self.branch)
        commit(self.branch)
        code, out = self.judge(self.branch, "--pull-request")
        self.assertEqual(code, 0, out)
        self.assertIn("not a results pull request", out)
        self.assertIn("NOTHING WAS JUDGED", out)
        self.assertIn(RECORD, out)
        self.assertNotIn("PASS", out)

    def test_pull_request_whose_changes_cannot_be_listed_is_refused(self):
        put(self.branch, RESULT, self.good)
        commit(self.branch)
        git(self.branch, "update-ref", "-d", "refs/remotes/origin/main")
        self.refused(*self.judge(self.branch, "--pull-request"))


if __name__ == "__main__":
    unittest.main()
