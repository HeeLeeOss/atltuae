"""Re-run every problem's checker tests and every result file, for the person who verifies.

Usage, from the repository root on the default branch: python -I -B problems/verify_all.py

For each problems/<id>/ that has a check.py, this runs the checker's own tests,
then `python -I -B problems/<id>/check.py <file>` on every file in
any results/ folder under problems/<id>/work/, and prints one line per file with the checker's own
output. It decides nothing itself: each verdict is the checker's. Exit 0 only when
every test suite passes and every result file passes. Standard library only.
"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    failures = 0
    for name in sorted(os.listdir(ROOT)):
        folder = os.path.join(ROOT, name)
        check = os.path.join(folder, "check.py")
        if not os.path.isfile(check):
            continue
        tests = subprocess.run(
            [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", folder],
            capture_output=True,
            text=True,
        )
        status = "ok" if tests.returncode == 0 else "FAILED"
        failures += tests.returncode != 0
        print("%s tests %s" % (name, status))
        work = os.path.join(folder, "work")
        for where, _, files in sorted(os.walk(work)):
            if os.path.basename(where) != "results":
                continue
            for result in sorted(files):
                path = os.path.join(where, result)
                done = subprocess.run(
                    [sys.executable, "-I", "-B", check, path], capture_output=True, text=True
                )
                failures += done.returncode != 0
                line = done.stdout.strip() or "(no output, exit %d)" % done.returncode
                print("%s %s: %s" % (name, os.path.relpath(path, folder), line))
    print("all passed" if failures == 0 else "%d failed" % failures)
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
