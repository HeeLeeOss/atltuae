"""Tests for the batch as a whole: records, statements and task files.

Run: python -I -B problems/test_batch.py
"""

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TASKS = os.path.join(ROOT, "tasks")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,63}")
SERVED = {"open", "in-progress"}


def in_review():
    """The task files that the generator leaves on their older text while a pull request is open."""
    spec = importlib.util.spec_from_file_location("make_tasks", os.path.join(HERE, "make_tasks.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.IN_REVIEW


def problem_ids():
    return sorted(
        name
        for name in os.listdir(HERE)
        if os.path.isfile(os.path.join(HERE, name, "check.py"))
    )


def batch_tasks():
    tasks = []
    for name in sorted(os.listdir(TASKS)):
        if name.startswith("atltuae-batch-") and name.endswith(".json"):
            with open(os.path.join(TASKS, name), encoding="utf-8") as handle:
                tasks.append((name, json.load(handle)))
    return tasks


def record(problem):
    with open(os.path.join(HERE, problem, "instances.tsv"), encoding="ascii") as handle:
        lines = handle.read().split("\n")
    return lines[0], [line.split("\t") for line in lines[1:] if line]


class BatchTest(unittest.TestCase):
    def test_task_files_equal_the_generator_output(self):
        done = subprocess.run(
            [sys.executable, "-I", "-B", os.path.join(HERE, "make_tasks.py"), "--check"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(done.returncode, 0, done.stdout)

    def test_the_generator_refuses_an_instance_with_a_shipped_example(self):
        with tempfile.TemporaryDirectory() as root:
            copy = os.path.join(root, "problems")
            shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns("work", "__pycache__"))
            os.mkdir(os.path.join(root, "tasks"))
            path = os.path.join(copy, "vdw-lower-bounds", "instances.tsv")
            with open(path, encoding="ascii") as handle:
                text = handle.read()
            for kind in ("example", "calibration", "open"):
                with self.subTest(kind):
                    with open(path, "w", encoding="ascii", newline="\n") as handle:
                        handle.write(text.replace("W-2-4\texample\t", "W-2-4\t%s\t" % kind))
                    done = subprocess.run(
                        [sys.executable, "-I", "-B", os.path.join(copy, "make_tasks.py"), "--write"],
                        capture_output=True,
                        text=True,
                        timeout=120,
                    )
                    self.assertEqual(done.returncode == 0, kind == "example", done.stdout + done.stderr)
                    if kind != "example":
                        self.assertIn("refused: vdw-lower-bounds W-2-4", done.stderr)

    def test_no_shipped_example_meets_a_task(self):
        for name, task in batch_tasks():
            _, problem, _, instance, _ = task["output"].split("/")
            with self.subTest(name):
                self.assertFalse(os.path.exists(os.path.join(HERE, problem, "examples", "good", instance + ".txt")))

    def test_reported_values_are_not_called_known(self):
        status = {(p, row[0]): row[2] for p in problem_ids() for row in record(p)[1]}
        for name, task in batch_tasks():
            _, problem, _, instance, _ = task["output"].split("/")
            text = task["title"] + task["context"] + task["objective"]
            with self.subTest(name):
                if status[(problem, instance)] == "reported-exact":
                    self.assertIn("reported optimum", text)
                    self.assertNotIn("known", text)

    def test_the_generator_leaves_tasks_that_are_not_open_alone(self):
        with tempfile.TemporaryDirectory() as root:
            shutil.copytree(HERE, os.path.join(root, "problems"), ignore=shutil.ignore_patterns("work", "__pycache__"))
            shutil.copytree(TASKS, os.path.join(root, "tasks"))
            done_task = os.path.join(root, "tasks", "atltuae-batch-vdw-2-3.json")
            reviewed = os.path.join(root, "tasks", "atltuae-batch-ca-t2-k10-v3.json")
            open_task = os.path.join(root, "tasks", "atltuae-batch-vdw-2-5.json")

            def make(mode):
                script = os.path.join(root, "problems", "make_tasks.py")
                return subprocess.run([sys.executable, "-I", "-B", script, mode], capture_output=True, timeout=120).returncode

            def change(path, old, new):
                with open(path, encoding="utf-8") as handle:
                    text = handle.read()
                self.assertIn(old, text)
                with open(path, "w", encoding="utf-8", newline="\n") as handle:
                    handle.write(text.replace(old, new))
                with open(path, "rb") as handle:
                    return handle.read()

            self.assertEqual(make("--check"), 0)
            kept = [
                (done_task, change(done_task, '"status": "open"', '"status": "done",\n  "note": "kept"')),
                (reviewed, change(reviewed, "14 rows", "14  rows")),
            ]
            self.assertEqual(make("--check"), 0)
            self.assertEqual(make("--write"), 0)
            for path, data in kept:
                with open(path, "rb") as handle:
                    self.assertEqual(handle.read(), data)
            change(open_task, "Never edit a problem record", "Edit a problem record")
            self.assertEqual(make("--check"), 1)
            self.assertEqual(make("--write"), 0)
            self.assertEqual(make("--check"), 0)
            for path in (open_task, done_task):
                os.remove(path)
                self.assertEqual(make("--check"), 1)
                self.assertEqual(make("--write"), 0)

    def test_open_tasks_ask_only_for_what_the_diff_shows(self):
        checked = 0
        for name, task in batch_tasks():
            if task["status"] != "open" or name in in_review():
                continue
            checked += 1
            with self.subTest(name):
                criteria = " ".join(task["acceptanceCriteria"])
                self.assertNotIn("pull request", criteria.lower())
                notes = task["output"] + "NOTES.md"
                self.assertGreaterEqual(sum(notes in line for line in task["acceptanceCriteria"]), 6)
                for phrase in ("exactly as printed", "test_check.py", "AI-assisted", "not to be merged until a person has run problems/verify_all.py from the default branch"):
                    self.assertIn(phrase, criteria)
                self.assertNotIn("no network", task["context"])
                for phrase in (
                    "Do not use the network or install any package",
                    "Do not run the repository's JavaScript checks",
                    "do not install Node",
                    "Do not run problems/verify_all.py",
                ):
                    self.assertIn(phrase, task["context"])
        self.assertGreater(checked, 0)

    def test_every_task_is_a_valid_independent_batch_task(self):
        tasks = batch_tasks()
        self.assertGreaterEqual(len(tasks), 80)
        self.assertLessEqual(len(tasks), 250)  # both batch waves and the Erdos tasks (docs/erdos-problems.md)
        outputs = set()
        for name, task in tasks:
            with self.subTest(name):
                self.assertEqual(name, task["id"] + ".json")
                for key in ("id", "title", "project", "type", "lane", "priority", "domain", "riskTier",
                            "urgent", "deliverable", "tokenEstimate", "status", "context", "objective",
                            "acceptanceCriteria", "resources", "output", "outputLicense", "requestor",
                            "verifiedNeed"):
                    self.assertIn(key, task)
                self.assertNotIn("after", task)
                self.assertNotIn("performedBy", task)
                self.assertNotIn("lifecycle", task)
                self.assertEqual(task["riskTier"], "medium")
                self.assertEqual(task["lane"], "donated")
                self.assertIn(task["priority"], {"high", "medium"})
                self.assertIn(task["tokenEstimate"], {"medium", "large"})
                match = re.fullmatch(r"problems/([a-z-]+)/work/([A-Za-z0-9-]+)/", task["output"])
                self.assertIsNotNone(match)
                problem, instance = match.groups()
                self.assertIn(problem, problem_ids())
                self.assertIn(instance, [row[0] for row in record(problem)[1]])
                self.assertNotIn(task["output"], outputs, "two tasks write the same folder")
                outputs.add(task["output"])
                text = task["context"] + task["objective"]
                for phrase in ("Commit every passing result at once", "resume point",
                               "never touch another instance's folder", "Never edit a problem record, a checker"):
                    self.assertIn(phrase, text)
                self.assertTrue(any("check.py" in c and "PASS" in c for c in task["acceptanceCriteria"]))

    def test_only_open_instances_get_the_long_launch(self):
        seen = set()
        for name, task in batch_tasks():
            if task["status"] != "open" or name in in_review():
                continue
            with self.subTest(name):
                calibration = task["title"].startswith("Calibration:")
                seen.add(calibration)
                text = task["context"] + task["objective"]
                self.assertEqual("about one hour per launch" in text, calibration)
                for phrase in ("up to six hours per launch", "finish within six hours", "at least three methods that differ in kind",
                               "about 150 turns", "about 15 GB"):
                    self.assertEqual(phrase in text, not calibration, phrase)
                self.assertEqual("differ in kind" in task["acceptanceCriteria"][3], not calibration)
        self.assertEqual(seen, {True, False})

    def test_calibration_comes_first(self):
        for name, task in batch_tasks():
            with self.subTest(name):
                calibration = task["title"].startswith("Calibration:")
                self.assertEqual(task["priority"], "high" if calibration else "medium")

    def test_records_are_well_formed(self):
        for problem in problem_ids():
            with self.subTest(problem):
                header, rows = record(problem)
                self.assertEqual(header, "instance\tkind\tstatus\tbest\tsource")
                names = [row[0] for row in rows]
                self.assertEqual(len(names), len(set(names)))
                for row in rows:
                    self.assertEqual(len(row), 5, row)
                    self.assertTrue(NAME.fullmatch(row[0]), row)
                    self.assertIn(row[1], {"calibration", "open", "example"}, row)
                    self.assertIn(row[2], {"exact", "reported-exact", "best-known", "published"}, row)
                    if row[1] == "open":
                        self.assertEqual(row[2], "best-known", row)
                    self.assertIn("2026", row[4], row)
                    self.assertTrue(re.fullmatch(r"[0-9]+|0\.[0-9]+", row[3]), row)
                shipped = {row[0] + ".txt" for row in rows if row[1] == "example"}
                self.assertEqual(shipped, set(os.listdir(os.path.join(HERE, problem, "examples", "good"))))
                good = os.listdir(os.path.join(HERE, problem, "examples", "good"))
                self.assertTrue(all(name[:-4] in names for name in good))

    def test_no_served_problem_has_a_pending_statement(self):
        served = {task["output"].split("/")[1] for _, task in batch_tasks() if task["status"] in SERVED}
        for problem in problem_ids():
            with self.subTest(problem):
                with open(os.path.join(HERE, problem, "PROBLEM.md"), encoding="utf-8") as handle:
                    text = handle.read()
                if problem in served:
                    self.assertNotIn("PENDING", text)
                    self.assertIn("Retrieved", text)
                    self.assertRegex(text, r"Retrieved \| 20[0-9]{2}-[0-9]{2}-[0-9]{2}")


if __name__ == "__main__":
    unittest.main()
