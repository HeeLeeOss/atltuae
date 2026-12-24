"""Tests for verify_all.py. Run: python -I -B problems/test_verify_all.py

A small repository holding a copy of problems/ stands in for the remote. Each
test clones it twice: as the default branch's checkout, where verify_all.py
runs, and as the place where a pull request is written. The pull request's
commit is fetched into the first clone and judged, the way a person or CI does
it. In the copy the vdw-lower-bounds example W-2-4 is a calibration instance,
so its shipped colouring can stand in for a result. Needs git.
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
    git(root, "commit", "-q", "--allow-empty", "-m", message)
    return git(root, "rev-parse", "HEAD")


class VerifyAllTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.template = os.path.join(cls.shared.name, "template")
        shutil.copytree(
            HERE, os.path.join(cls.template, "problems"), ignore=shutil.ignore_patterns("work", "__pycache__", "*.pyc")
        )
        record = read(cls.template, RECORD).decode("ascii").replace("\r\n", "\n")
        changed = record.replace("W-2-4\texample\texact\t35\t", ROW)
        assert changed != record
        put(cls.template, RECORD, changed)
        put(cls.template, "README.md", "readme\n")
        git(cls.shared.name, "init", "-q", "-b", "main", cls.template)
        commit(cls.template, "base")
        cls.good = read(HERE, "vdw-lower-bounds/examples/good/W-2-4.txt")
        cls.bad = cls.good.replace(b"1", b"0", 3)

    @classmethod
    def tearDownClass(cls):
        cls.shared.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.start(self.template)

    def start(self, template, prefix=""):
        """A fresh remote, the default branch's checkout and a pull request's clone."""
        self.origin = os.path.join(self.tmp.name, prefix + "origin.git")
        git(self.tmp.name, "clone", "-q", "--bare", template, self.origin)
        self.default = os.path.join(self.tmp.name, prefix + "default")
        self.branch = os.path.join(self.tmp.name, prefix + "branch")
        git(self.tmp.name, "clone", "-q", self.origin, self.default)
        git(self.tmp.name, "clone", "-q", self.origin, self.branch)
        self.script = os.path.join(self.default, "problems", "verify_all.py")

    def tearDown(self):
        self.tmp.cleanup()

    def judge(self, commit_id, *more):
        """Fetch the pull request's commit into the default checkout and judge it."""
        git(self.default, "fetch", "-q", self.branch, commit_id)
        return run(self.script, "FETCH_HEAD", "--expect", commit_id, *more)

    def pull(self, changes, remove=()):
        for rel, data in changes.items():
            put(self.branch, rel, data)
        for rel in remove:
            os.remove(os.path.join(self.branch, *rel.split("/")))
        return self.judge(commit(self.branch))

    def reset(self):
        git(self.branch, "checkout", "-q", "--detach", "origin/main")

    def tamper(self, root):
        """Lower the value to beat for W-2-4 from 35 to 5, as an open instance."""
        text = read(root, RECORD).decode("ascii")
        self.assertIn(ROW, text)
        put(root, RECORD, text.replace(ROW, "W-2-4\topen\tbest-known\t5\t"))

    def refused(self, code, out, reason=""):
        self.assertEqual(code, 2, out)
        self.assertIn("REFUSED", out)
        self.assertIn(reason, out)
        self.assertNotIn("PASS", out)
        self.assertNotIn("IMPROVES", out)

    # Which commit is judged

    def test_names_the_judged_commit_first_and_in_the_summary(self):
        put(self.branch, RESULT, self.good)
        sha = commit(self.branch)
        code, out = self.judge(sha)
        self.assertEqual(code, 0, out)
        lines = out.strip().split("\n")
        self.assertEqual(lines[0], "judging commit " + sha)
        self.assertTrue(lines[-1].startswith("commit %s: judged 1 of 1: 1 PASS" % sha), out)
        self.assertIn(git(self.default, "rev-parse", "HEAD"), lines[1])
        self.assertIn("asked now", lines[2])

    def test_a_working_file_over_a_false_committed_result_is_not_read(self):
        put(self.branch, RESULT, self.bad)
        sha = commit(self.branch)
        put(self.branch, RESULT, self.good)
        code, out = self.judge(sha)
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL vdw-lower-bounds", out)
        self.assertNotIn("MATCHES 35", out)
        # The same with the pull request checked out where verify_all.py runs.
        git(self.default, "checkout", "-q", "FETCH_HEAD")
        put(self.default, RESULT, self.good)
        self.refused(*run(self.script, sha, "--expect", sha))

    def test_a_dirty_good_file_cannot_be_hidden_in_the_default_checkout(self):
        put(self.branch, RESULT, self.bad)
        sha = commit(self.branch)
        put(self.default, RESULT, self.good)
        self.refused(*self.judge(sha), "not clean")

    def test_expect_must_be_the_full_judged_commit(self):
        put(self.branch, RESULT, self.good)
        first = commit(self.branch)
        put(self.branch, NOTES, "more")
        second = commit(self.branch)
        self.assertEqual(self.judge(second)[0], 0)
        self.refused(*run(self.script, "FETCH_HEAD", "--expect", first), "is commit " + second)
        for short in (second[:12], second[:39], second + "0", "FETCH_HEAD", "", second[:-1] + "g"):
            with self.subTest(short):
                self.refused(*run(self.script, "FETCH_HEAD", "--expect", short), "full commit")
        unknown = "0123456789" * 4
        self.refused(*run(self.script, unknown, "--expect", unknown), "no such commit")
        self.refused(*run(self.script, "--upload-pack=x", "--expect", second))
        for args in ((), ("FETCH_HEAD",), ("--expect", second), ("FETCH_HEAD", "--expect")):
            with self.subTest(args):
                code, out = run(self.script, *args)
                self.assertEqual(code, 2, out)
                self.assertNotIn("PASS", out)

    def test_the_previous_pull_request_is_never_judged_again_by_mistake(self):
        put(self.branch, RESULT, self.good)
        self.assertEqual(self.judge(commit(self.branch))[0], 0)
        self.reset()
        put(self.branch, RESULT, self.bad)
        second = commit(self.branch)
        # The second fetch was forgotten, so FETCH_HEAD is still the first pull request.
        self.refused(*run(self.script, "FETCH_HEAD", "--expect", second))
        self.assertEqual(self.judge(second)[0], 1)

    def test_there_is_no_mode_that_reads_a_folder_or_loose_files(self):
        put(self.branch, RESULT, self.good)
        path = os.path.join(self.branch, *RESULT.split("/"))
        sha = commit(self.branch)
        for args in (
            (self.branch,),
            (self.branch, "--pull-request"),
            (self.branch, "--pull-request", "7", "--expect", sha),
            ("--files", path),
            (self.branch, "--expect", sha),
            (path, "--expect", sha),
        ):
            with self.subTest(args):
                code, out = run(self.script, *args)
                self.assertEqual(code, 2, out)
                self.assertNotIn("PASS", out)

    def open_pull_request(self, number, sha):
        """What the remote does for a pull request: refs/pull/<number>/head names its last commit."""
        git(self.branch, "push", "-q", "-f", "origin", "%s:refs/pull/%d/head" % (sha, number))

    def judge_number(self, number, sha):
        return run(self.script, "--pull-request", str(number), "--expect", sha)

    def test_a_pull_request_is_judged_by_its_number(self):
        put(self.branch, RESULT, self.good)
        sha = commit(self.branch)
        self.open_pull_request(7, sha)
        self.refused(*self.judge_number(7, sha), "Fetch the pull request first")
        git(self.default, "fetch", "-q", "origin", "pull/7/head")
        code, out = self.judge_number(7, sha)
        self.assertEqual(code, 0, out)
        lines = out.strip().split("\n")
        self.assertEqual(lines[0], "judging pull request 7, commit " + sha)
        self.assertTrue(lines[-1].startswith("pull request 7, commit %s: judged 1 of 1: 1 PASS" % sha), out)

    def test_a_number_whose_head_is_another_commit_is_refused(self):
        put(self.branch, RESULT, self.good)
        first = commit(self.branch)
        self.open_pull_request(7, first)
        put(self.branch, NOTES, "pushed after the person copied the commit")
        second = commit(self.branch)
        self.open_pull_request(8, second)
        git(self.default, "fetch", "-q", "origin", "pull/7/head", "pull/8/head")
        self.assertEqual(self.judge_number(7, first)[0], 0)
        self.refused(*self.judge_number(8, first), "pull request 8 is at commit " + second)
        self.open_pull_request(7, second)
        self.refused(*self.judge_number(7, first), "pull request 7 is at commit " + second)

    def test_a_number_that_does_not_exist_or_cannot_be_asked_is_refused(self):
        put(self.branch, RESULT, self.good)
        sha = commit(self.branch)
        git(self.default, "fetch", "-q", self.branch, sha)
        self.refused(*self.judge_number(9, sha), "has no pull request 9")
        for bad in ("0", "07", "-1", "x", "7/head", "*", ""):
            with self.subTest(bad):
                self.refused(*self.judge_number(bad, sha), "--pull-request needs a number")
        self.open_pull_request(7, sha)
        git(self.default, "remote", "set-url", "origin", os.path.join(self.tmp.name, "gone.git"))
        self.refused(*self.judge_number(7, sha))

    def test_nothing_judged_also_names_the_pull_request(self):
        put(self.branch, NOTES, "tried, no result")
        sha = commit(self.branch)
        self.open_pull_request(7, sha)
        git(self.default, "fetch", "-q", "origin", "pull/7/head")
        code, out = self.judge_number(7, sha)
        self.assertEqual(code, 0, out)
        self.assertIn("pull request 7, commit %s: NOTHING WAS JUDGED" % sha, out)

    def test_the_documented_procedure_uses_no_second_folder(self):
        document = os.path.join(os.path.dirname(HERE), "docs", "problem-batch.md")
        with open(document, encoding="utf-8") as handle:
            text = handle.read()
        for word in ("worktree", "../judge", "separate folder", "--files"):
            self.assertNotIn(word, text)
        steps = text[text.index("**The person**") :]
        fetch, check = steps.index("git fetch origin"), steps.index("problems/verify_all.py --pull-request <number> --expect")
        self.assertLess(fetch, check)
        self.assertNotRegex(steps[:check], r"git (diff|checkout|clone)")

    # Which checkers judge it

    def test_a_rewritten_local_origin_main_is_refused(self):
        put(self.branch, RESULT, self.good)
        sha = commit(self.branch)
        self.tamper(self.default)
        commit(self.default)
        git(self.default, "update-ref", "refs/remotes/origin/main", "HEAD")
        self.refused(*self.judge(sha), "the remote's main is at commit")

    def test_a_stale_checkout_is_refused(self):
        put(self.branch, RESULT, self.good)
        sha = commit(self.branch)
        self.assertEqual(self.judge(sha)[0], 0)
        other = os.path.join(self.tmp.name, "other")
        git(self.tmp.name, "clone", "-q", self.origin, other)
        put(other, "README.md", "moved on\n")
        commit(other)
        git(other, "push", "-q", "origin", "main")
        self.refused(*self.judge(sha), "the remote's main is at commit")
        git(self.default, "pull", "-q", "--ff-only")
        self.assertEqual(self.judge(sha)[0], 0)

    def test_an_unreachable_remote_is_a_refusal(self):
        put(self.branch, RESULT, self.good)
        sha = commit(self.branch)
        git(self.default, "remote", "set-url", "origin", os.path.join(self.tmp.name, "gone.git"))
        self.refused(*self.judge(sha), "cannot ask the remote")
        git(self.default, "remote", "remove", "origin")
        self.refused(*self.judge(sha))

    def test_refuses_without_git_or_outside_a_repository(self):
        put(self.branch, RESULT, self.good)
        sha = commit(self.branch)
        self.assertEqual(self.judge(sha)[0], 0)
        env = dict(os.environ, PATH=self.tmp.name)
        self.refused(*run(self.script, "FETCH_HEAD", "--expect", sha, env=env))
        loose = os.path.join(self.tmp.name, "copy")
        shutil.copytree(os.path.join(self.default, "problems"), os.path.join(loose, "problems"))
        self.refused(*run(os.path.join(loose, "problems", "verify_all.py"), "HEAD", "--expect", sha))

    def test_the_pull_requests_own_copy_is_refused(self):
        self.tamper(self.branch)
        put(self.branch, RESULT, self.good)
        sha = commit(self.branch)
        own = os.path.join(self.branch, "problems", "verify_all.py")
        self.refused(*run(own, "HEAD", "--expect", sha), "the remote's main is at commit")

    def test_a_changed_checker_tree_is_refused_even_if_git_is_told_to_ignore_it(self):
        put(self.branch, RESULT, self.good)
        sha = commit(self.branch)
        check = read(self.default, VDW + "/check.py")

        def hide():
            self.tamper(self.default)
            git(self.default, "update-index", "--assume-unchanged", RECORD)

        def ignore():
            put(self.default, ".git/info/exclude", "problems/new/\n")
            put(self.default, "problems/new/check.py", "x = 1\n")

        cases = {
            "changed checker": lambda: put(self.default, VDW + "/check.py", check + b"\n# x\n"),
            "extra file": lambda: put(self.default, "problems/new/check.py", "x = 1\n"),
            "missing file": lambda: os.remove(os.path.join(self.default, *RECORD.split("/"))),
            "changed file elsewhere": lambda: put(self.default, "README.md", "x\n"),
            "hidden change": hide,
            "ignored extra file": ignore,
        }
        for name, change in cases.items():
            with self.subTest(name):
                change()
                self.refused(*self.judge(sha))
                git(self.default, "update-index", "--no-assume-unchanged", RECORD)
                git(self.default, "checkout", "-q", "--", ".")
                put(self.default, ".git/info/exclude", "")
                git(self.default, "clean", "-fdq")
        self.assertEqual(self.judge(sha)[0], 0)

    # Nothing from the pull request runs

    def test_planted_code_in_the_pull_request_is_never_executed(self):
        markers = os.path.join(self.tmp.name, "markers")
        os.makedirs(markers)
        work = VDW + "/work"
        put(self.branch, RESULT, self.good)
        put(self.branch, work + "/W-2-3/results/W-2-3.txt", "problem: vdw-lower-bounds\n\nnot a colouring\n")
        inside = [
            work + "/__init__.py",
            work + "/conftest.py",
            work + "/check.py",
            work + "/sitecustomize.py",
            work + "/W-2-4/results/check.py",
            work + "/W-2-4/results/re.py",
            work + "/W-2-4/results/os.py",
        ]
        outside = [
            "sitecustomize.py",
            "usercustomize.py",
            "problems/sitecustomize.py",
            "problems/verify_all.py",
            "problems/make_tasks.py",
            VDW + "/check.py",
            VDW + "/test_check.py",
        ]
        for planted in (inside, outside):
            for rel in planted:
                marker = os.path.join(markers, rel.replace("/", "_"))
                put(self.branch, rel, "open(%r, 'w').write('ran')\nprint('PASS planted')\n" % marker)
            code, out = self.judge(commit(self.branch))
            self.assertEqual(os.listdir(markers), [], out)
            self.assertNotIn("PASS planted", out)
            self.assertEqual(code, 1, out)
            if planted is inside:
                self.assertIn("vdw-lower-bounds W-2-4: PASS vdw-lower-bounds W-2-4 MATCHES 35 (exit 0)", out)
                self.assertIn("vdw-lower-bounds W-2-3: ERROR vdw-lower-bounds", out)

    # Verdicts

    def test_a_good_pull_request_passes(self):
        code, out = self.pull(
            {
                RESULT: self.good,
                NOTES: "notes",
                VDW + "/work/W-2-4/search/find.py": "x = 1\n",
                VDW + "/work/W-2-4/state/best.txt": "1",
            }
        )
        self.assertEqual(code, 0, out)
        self.assertIn("judged 1 of 1: 1 PASS (0 IMPROVES, 1 MATCHES, 0 REACHES), 0 VALID-BELOW", out)

    def test_valid_below_is_not_accepted(self):
        code, out = self.pull({RESULT: "problem: vdw-lower-bounds\ncolours: 2\nap-length: 4\nn: 1\n\n0\n"})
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
        for rel in cases:
            with self.subTest(rel):
                self.reset()
                code, out = self.pull({rel: self.good})
                self.assertEqual(code, 1, out)
                self.assertIn("UNEXPECTED", out)
                self.assertIn("judged 0 of 0", out)

    def test_links_and_submodules_are_not_results(self):
        target = put(self.tmp.name, "target", "../../../examples/good/W-2-4.txt")
        blob = git(self.branch, "hash-object", "-w", "--no-filters", target)
        for mode, name in (("120000", blob), ("160000", git(self.branch, "rev-parse", "HEAD"))):
            with self.subTest(mode):
                self.reset()
                git(self.branch, "update-index", "--add", "--cacheinfo", "%s,%s,%s" % (mode, name, RESULT))
                git(self.branch, "commit", "-q", "-m", "link")
                sha = git(self.branch, "rev-parse", "HEAD")
                git(self.branch, "reset", "-q", "--hard")
                code, out = self.judge(sha)
                self.assertEqual(code, 1, out)
                self.assertIn("UNEXPECTED", out)

    def test_a_result_whose_name_does_not_match_its_contents_fails(self):
        code, out = self.pull({VDW + "/work/W-2-9/results/W-2-9.txt": self.good})
        self.assertEqual(code, 1, out)
        self.assertIn("ERROR vdw-lower-bounds the file name does not match its contents", out)

    def test_a_timeout_is_not_judged_never_pass_or_fail(self):
        put(self.branch, RESULT, self.good)
        code, out = self.judge(commit(self.branch), "--timeout", "0.001")
        self.assertEqual(code, 1, out)
        self.assertIn("NOT JUDGED vdw-lower-bounds W-2-4", out)
        self.assertIn("0 PASS", out)

    def test_an_oversized_file_is_not_judged(self):
        code, out = self.pull({RESULT: self.good + b"\n" * (8 * 1024 * 1024)})
        self.assertEqual(code, 1, out)
        self.assertIn("NOT JUDGED vdw-lower-bounds W-2-4: larger than 8 MiB", out)

    def test_checker_output_is_escaped(self):
        template = os.path.join(self.tmp.name, "fake")
        put(template, "problems/verify_all.py", read(self.default, "problems/verify_all.py"))
        put(template, "problems/fake/check.py", "print('\\x1b[2K\\x1b[1GPASS fake x MATCHES 1')\n")
        put(template, "problems/fake/instances.tsv", "instance\tkind\tstatus\tbest\tsource\nx\topen\tbest-known\t1\ttest\n")
        git(self.tmp.name, "init", "-q", "-b", "main", template)
        commit(template)
        self.start(template, "fake-")
        code, out = self.pull({"problems/fake/work/x/results/x.txt": "anything"})
        self.assertEqual(code, 1, out)
        self.assertNotIn("\x1b", out)
        self.assertIn("\\x1b[2K", out)

    # What the pull request changes

    def test_a_pull_request_that_also_changes_anything_else_fails(self):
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
        for rel, data in cases.items():
            for work in (RESULT, NOTES):
                with self.subTest((rel, work)):
                    self.reset()
                    code, out = self.pull({rel: data, work: self.good})
                    self.assertEqual(code, 1, out)
                    self.assertIn("FAILED: a results pull request may change only", out)
                    self.assertIn(rel, out)
                    self.assertNotIn("PASS", out)

    def test_a_pull_request_that_moves_a_checker_into_work_fails(self):
        os.makedirs(os.path.join(self.branch, *(VDW + "/work/W-2-4/search").split("/")))
        git(self.branch, "mv", VDW + "/check.py", VDW + "/work/W-2-4/search/check.py")
        code, out = self.judge(commit(self.branch))
        self.assertEqual(code, 1, out)
        self.assertIn(VDW + "/check.py", out)

    def merged(self, changes):
        template = os.path.join(self.tmp.name, "merged")
        git(self.tmp.name, "clone", "-q", self.origin, template)
        for rel, data in changes.items():
            put(template, rel, data)
        commit(template)
        self.start(template, "merged-")

    def test_a_pull_request_that_deletes_a_result_fails(self):
        self.merged({RESULT: self.good})
        code, out = self.pull({NOTES: "notes"}, remove=[RESULT])
        self.assertEqual(code, 1, out)
        self.assertIn("deleted", out)

    def test_only_the_results_the_pull_request_changes_are_judged(self):
        self.merged({VDW + "/work/W-2-9/results/W-2-9.txt": "merged earlier\n"})
        code, out = self.pull({RESULT: self.good})
        self.assertEqual(code, 0, out)
        self.assertIn("judged 1 of 1", out)

    def test_a_pull_request_with_notes_only_says_nothing_was_judged(self):
        code, out = self.pull({NOTES: "tried, no result"})
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"commit [0-9a-f]{40}: NOTHING WAS JUDGED")
        self.assertNotIn("PASS", out)

    def test_a_pull_request_without_work_files_is_not_a_results_pull_request(self):
        self.tamper(self.branch)
        code, out = self.judge(commit(self.branch))
        self.assertEqual(code, 0, out)
        self.assertIn("not a results pull request", out)
        self.assertRegex(out, r"commit [0-9a-f]{40}: NOTHING WAS JUDGED")
        self.assertIn(RECORD, out)
        self.assertNotIn("PASS", out)

    def test_a_commit_that_changes_nothing_or_shares_no_history_is_refused(self):
        self.refused(*self.judge(git(self.branch, "rev-parse", "HEAD")), "changes nothing")
        git(self.branch, "checkout", "-q", "--orphan", "alone")
        put(self.branch, RESULT, self.good)
        self.refused(*self.judge(commit(self.branch)), "history")


if __name__ == "__main__":
    unittest.main()
