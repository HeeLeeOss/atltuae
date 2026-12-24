"""Randomised orbit search for a covering array CA(18; 3, 20, 2) with a chosen symmetry.

Usage (from the repository root):
    python -I -B problems/covering-arrays/work/CA-t3-k20-v2/search/orbits.py
        [--cycles 5,5,5] [--fold] [--steps S] [--workers W] [--minutes X] [--survey N]

A column is an 18-bit mask with nine 1s. Swapping the symbols of a column does
not affect coverage, so a mask and its complement are one candidate.

Symmetry: --cycles gives the cycle lengths of a row permutation g; rows left
over stay put. With --fold, the array is 9 rows followed by their complements,
and the cycles are those of g on the first 9 rows (the others move alike).
Candidates are grouped into orbits under g, and a set of whole orbits with 20
columns in total is looked for, so the array found is invariant under g.
--cycles 1 is no symmetry (apart from --fold, if given).

Three columns show all 8 patterns exactly when the third column takes both
values on each of the 4 cells into which the first two split the rows. The
search adds a random orbit, drops every orbit that no longer fits, and
backtracks when the orbits left have too few columns; after --steps additions
it stops. Each seed is one independent run and repeats exactly for the same
settings and Python version.

After each batch of seeds the checkpoint state/orbits.txt is replaced:
settings, next seed, time spent, how many runs ended at each number of columns.
Starting again with the same settings continues at the next seed; other
settings start a new count. When 20 columns are found the array is recounted
from its rows and written to the certificate file, and the search ends.
--survey N instead runs seeds 0 to N-1, prints the counts and writes nothing.
No array is read from anywhere. Standard library only.
"""

import argparse
import itertools
import multiprocessing
import os
import random
import sys
import time

ROWS, COLS = 18, 20
FULL = (1 << ROWS) - 1
NAME = "CA-t3-k20-v2"
WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(WORK, "state", "orbits.txt")
CERTIFICATE = os.path.join(WORK, "results", NAME + ".txt")

ORBITS = []  # filled once per process by prepare()


def row_permutation(cycles, fold):
    size = ROWS // 2 if fold else ROWS
    if sum(cycles) > size or min(cycles) < 1:
        sys.exit("--cycles must be positive and add up to at most %d" % size)
    image = list(range(ROWS))
    start = 0
    for length in cycles:
        for i in range(length):
            image[start + i] = start + (i + 1) % length
        start += length
    if fold:
        for r in range(size):
            image[size + r] = size + image[r]
    return image


def splits(cells, x):
    """Whether x takes both values on every cell."""
    for cell in cells:
        part = x & cell
        if not part or part == cell:
            return False
    return True


def cells_of(a, b):
    return (a & b, a & ~b, b & ~a, FULL & ~(a | b))


def prepare(cycles, fold):
    """All orbits of candidate columns that fit together with themselves."""
    image = row_permutation(cycles, fold)
    if fold:
        half = (1 << 9) - 1
        columns = [m | ((~m & half) << 9) for m in range(1 << 8)]
    else:
        columns = [
            sum(1 << r for r in chosen) for chosen in itertools.combinations(range(ROWS - 1), 9)
        ]
    top = 1 << (ROWS - 1)
    if fold:
        columns = [c ^ FULL if c & top else c for c in columns]
    seen = set()
    for column in columns:
        if column in seen:
            continue
        orbit = []
        c = column
        while c not in seen:
            seen.add(c)
            orbit.append(c)
            c = sum(1 << image[r] for r in range(ROWS) if c >> r & 1)
            if c & top:
                c ^= FULL
        if len(orbit) <= COLS and all(
            splits(cells_of(a, b), x) for a, b, x in itertools.combinations(orbit, 3)
        ):
            ORBITS.append(tuple(orbit))


def fitting(chosen, orbit, candidates):
    """The candidates that still fit once `orbit` joins the `chosen` columns."""
    cells = set()
    for i, a in enumerate(orbit):
        for b in itertools.chain(chosen, orbit[:i]):
            cells.update(cells_of(a, b))
    cells = sorted(cells, key=int.bit_count)
    kept = []
    for other in candidates:
        if other is orbit or not splits(cells, other[0]):
            continue
        # cells is invariant under g, so testing one column of `other` is enough;
        # pairs inside `other` still have to be tested against `orbit`.
        if all(
            splits(cells_of(orbit[0], x), y) for x, y in itertools.combinations(other, 2)
        ):
            kept.append(other)
    return kept


def run(job):
    seed, steps = job
    rng = random.Random(seed)
    best = []
    used = 0

    def extend(chosen, candidates):
        nonlocal best, used
        if len(chosen) > len(best):
            best = list(chosen)
        if len(best) == COLS:
            return True
        candidates = [o for o in candidates if len(chosen) + len(o) <= COLS]
        rng.shuffle(candidates)
        room = sum(map(len, candidates))
        while candidates and len(chosen) + room >= COLS and used < steps:
            orbit = candidates.pop()
            room -= len(orbit)
            used += 1
            rest = fitting(chosen, orbit, candidates)
            if extend(chosen + list(orbit), rest):
                return True
        return False

    extend([], list(ORBITS))
    return seed, best, used


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="ascii", newline="\n") as handle:
        handle.write(text)
    os.replace(path + ".tmp", path)


def save_certificate(columns):
    rows = [[c >> r & 1 for c in columns] for r in range(ROWS)]
    for chosen in itertools.combinations(range(COLS), 3):
        if len({tuple(row[c] for c in chosen) for row in rows}) != 8:
            sys.exit("internal fault: the array found is not a covering array")
    head = "problem: covering-arrays\nstrength: 3\nfactors: %d\nsymbols: 2\nrows: %d\n\n"
    body = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    write(CERTIFICATE, head % (COLS, ROWS) + body)


def load(settings):
    """(next seed, seconds, counts) from the checkpoint, if it has these settings."""
    try:
        with open(STATE, encoding="ascii") as handle:
            fields = dict(line.rstrip("\n").split(": ", 1) for line in handle)
    except FileNotFoundError:
        return 0, 0.0, {}
    if fields["settings"] != settings:
        return 0, 0.0, {}
    counts = {}
    for item in fields["columns x runs"].split():
        size, number = item.split("x")
        counts[int(size)] = int(number)
    return int(fields["next seed"]), float(fields["seconds"]), counts


def show(counts):
    return " ".join("%dx%d" % item for item in sorted(counts.items(), reverse=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cycles", default="5,5,5")
    parser.add_argument("--fold", action="store_true")
    parser.add_argument("--steps", type=int, default=2000)
    parser.add_argument("--workers", type=int, default=os.cpu_count())
    parser.add_argument("--minutes", type=float, default=10)
    parser.add_argument("--survey", type=int, default=0)
    args = parser.parse_args()
    cycles = [int(c) for c in args.cycles.split(",")]
    settings = "cycles=%s fold=%d steps=%d" % (args.cycles, args.fold, args.steps)
    began = time.time()
    prepare(cycles, args.fold)
    print("%s: %d orbits" % (settings, len(ORBITS)), flush=True)
    seed, before, counts = (0, 0.0, {}) if args.survey else load(settings)
    # fork, so that the workers inherit ORBITS
    with multiprocessing.get_context("fork").Pool(args.workers) as pool:
        while True:
            batch = args.survey or args.workers
            found = None
            jobs = [(s, args.steps) for s in range(seed, seed + batch)]
            for number, columns, used in pool.imap(run, jobs):
                counts[len(columns)] = counts.get(len(columns), 0) + 1
                if len(columns) == COLS and found is None:
                    found = number, columns, used
            seed += batch
            seconds = time.time() - began
            print("seeds to %d, %.1f s, columns x runs: %s" % (seed - 1, seconds, show(counts)))
            if found:
                print("first seed with %d columns: %d, after %d steps" % (COLS, found[0], found[2]))
            if args.survey:
                return
            if found:
                save_certificate(found[1])
            write(
                STATE,
                "settings: %s\nnext seed: %d\nseconds: %.1f\ncolumns x runs: %s\n"
                % (settings, seed, before + seconds, show(counts)),
            )
            if found or seconds > 60 * args.minutes:
                return


if __name__ == "__main__":
    main()
