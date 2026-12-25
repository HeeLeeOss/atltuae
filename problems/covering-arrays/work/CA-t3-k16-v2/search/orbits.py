"""Orbit search for a covering array CA(17; 3, 16, 2) with a chosen symmetry.

Usage (from the repository root):
    python -I -B problems/covering-arrays/work/CA-t3-k16-v2/search/orbits.py
        [--cycles 8,8,1] [--seed S] [--minutes X] [--workers W] [--survey]

A column is a set of the 17 rows, held as a 17-bit number (the rows showing 1).
Swapping 0 and 1 in a column changes nothing about coverage, so a column and its
complement count as one. The symmetry is a permutation g of the rows with the
cycle lengths given by --cycles (they must add up to 17). The array looked for has
a column set that g maps to itself, up to complements: it is a union of orbits.

Every column must have 7 to 10 ones. The rows showing 0 (or 1) in it must form a
strength-2 array on the other 15 columns, and 6 rows allow at most 10 columns
(Kleitman and Spencer 1973; Katona 1973), so 7 rows are needed on each side.

Method: list every orbit of at most 16 columns whose own column triples are all
good (show all 8 patterns), shuffle the list with --seed, and search
depth first for orbits that fit together with exactly 16 columns. Top-level branch
i uses orbit i and only later orbits, so running every branch tries every
union exactly once: an exhausted list means no such array has that symmetry.

After each batch of branches the checkpoint state/orbits.txt is replaced
(settings, next branch, seconds). The same settings continue at the next branch;
other settings start again at 0. On success the array is checked directly from its
rows, written to the certificate file, and the search ends.
--survey stops at the first array too, but writes nothing and ignores the
checkpoint. No array is read from anywhere. Standard library only.
"""

import argparse
import itertools
import multiprocessing
import os
import random
import sys
import time

ROWS, COLS = 17, 16
FULL = (1 << ROWS) - 1
NAME = "CA-t3-k16-v2"
FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKPOINT = os.path.join(FOLDER, "state", "orbits.txt")
CERTIFICATE = os.path.join(FOLDER, "results", NAME + ".txt")

ORBITS = []


def good(a, b, c):
    """Do three columns show all 8 patterns?"""
    both, only_a, only_b = a & b, a & ~b, b & ~a
    neither = FULL & ~(a | b)
    return bool(
        both & c and both & ~c and only_a & c and only_a & ~c
        and only_b & c and only_b & ~c and neither & c and neither & ~c
    )


def list_orbits(cycles, seed):
    """All internally good orbits of at most 16 column classes, shuffled."""
    image, start = [], 0
    for length in cycles:
        image += [start + (i + 1) % length for i in range(length)]
        start += length

    def move(column):
        out = 0
        for row in range(ROWS):
            if column >> row & 1:
                out |= 1 << image[row]
        # Of a column and its complement, keep the one with at most 8 ones.
        return out if out.bit_count() <= 8 else FULL ^ out

    seen, orbits = set(), []
    for size in (7, 8):
        for rows in itertools.combinations(range(ROWS), size):
            column = sum(1 << r for r in rows)
            if column in seen:
                continue
            orbit = [column]
            following = move(column)
            while following != column:
                orbit.append(following)
                following = move(following)
            seen.update(orbit)
            if len(orbit) <= COLS and all(good(*t) for t in itertools.combinations(orbit, 3)):
                orbits.append(tuple(orbit))
    random.Random(seed).shuffle(orbits)
    return orbits


def fits(chosen, added, orbit):
    """Are all triples with a column of `added` and one of `orbit` good?

    `chosen` holds the columns before `added`. Every orbit is mapped to itself by
    the symmetry, so it is enough to try the first column of `added`.
    """
    a = added[0]
    for c in orbit:
        for b in chosen:
            if not good(a, b, c):
                return False
        for b in added[1:]:
            if not good(a, b, c):
                return False
    for b, c in itertools.combinations(orbit, 2):
        if not good(a, b, c):
            return False
    return True


def extend(chosen, added, candidates):
    """Depth-first search; returns 16 columns or None."""
    columns = chosen + added
    room = COLS - len(columns)
    if room == 0:
        return columns
    left = [o for o in candidates if len(o) <= room and fits(chosen, added, o)]
    total = sum(map(len, left))
    for i, orbit in enumerate(left):
        if total < room:
            break
        found = extend(columns, orbit, left[i + 1:])
        if found:
            return found
        total -= len(orbit)
    return None


def branch(i):
    return i, extend((), ORBITS[i], ORBITS[i + 1:])


def replace(path, text):
    """Write a file so that a cut-off launch leaves the old or the new one, never half."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="ascii", newline="\n") as handle:
        handle.write(text)
    os.replace(path + ".tmp", path)


def load(settings):
    """(next branch, seconds) for these settings."""
    try:
        with open(CHECKPOINT, encoding="ascii") as handle:
            fields = dict(line.split(": ", 1) for line in handle.read().splitlines())
    except FileNotFoundError:
        return 0, 0.0
    if fields["settings"] == settings:
        return int(fields["next branch"]), float(fields["seconds"])
    print("checkpoint is for other settings (%s): starting again" % fields["settings"])
    return 0, 0.0


def certificate(columns):
    """The certificate text, after a direct check from the rows."""
    table = [[column >> row & 1 for column in columns] for row in range(ROWS)]
    for chosen in itertools.combinations(range(COLS), 3):
        if len({tuple(row[c] for c in chosen) for row in table}) != 8:
            raise AssertionError("the search accepted an array that is not covering")
    body = "".join(" ".join(map(str, row)) + "\n" for row in table)
    return "problem: covering-arrays\nstrength: 3\nfactors: %d\nsymbols: 2\nrows: %d\n\n%s" % (
        COLS, ROWS, body)


def main():
    global ORBITS
    parser = argparse.ArgumentParser()
    parser.add_argument("--cycles", default="8,8,1")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--minutes", type=float, default=45.0)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--survey", action="store_true")
    args = parser.parse_args()
    cycles = [int(part) for part in args.cycles.split(",")]
    if min(cycles) < 1 or sum(cycles) != ROWS:
        parser.error("--cycles must be positive and add up to 17")
    settings = "cycles=%s seed=%d" % (args.cycles, args.seed)
    begin = time.monotonic()
    ORBITS = list_orbits(cycles, args.seed)
    first, spent = (0, 0.0) if args.survey else load(settings)
    sizes = {}
    for orbit in ORBITS:
        sizes[len(orbit)] = sizes.get(len(orbit), 0) + 1
    print("%s: %d orbits, {columns: orbits} %s, from branch %d"
          % (settings, len(ORBITS), dict(sorted(sizes.items())), first), flush=True)
    found = None
    # Workers are forked after ORBITS is made, so they share it.
    context = multiprocessing.get_context("fork")
    with context.Pool(args.workers) as pool:
        # One batch at a time, so "next branch" never skips an unfinished one.
        while first < len(ORBITS) and not found and time.monotonic() - begin < args.minutes * 60:
            batch = range(first, min(first + 4 * args.workers, len(ORBITS)))
            jobs = pool.imap(branch, batch)
            for i in batch:
                try:
                    _, columns = jobs.next(max(0.1, args.minutes * 60 - (time.monotonic() - begin)))
                except multiprocessing.TimeoutError:
                    break
                first = i + 1
                if columns:
                    found = i, columns
                    break
            else:
                if args.survey:
                    continue
            if not args.survey:
                if found:
                    replace(CERTIFICATE, certificate(found[1]))
                replace(CHECKPOINT, "settings: %s\nnext branch: %d\nseconds: %.1f\n"
                        % (settings, first, spent + time.monotonic() - begin))
        pool.terminate()
    seconds = time.monotonic() - begin
    if found:
        certificate(found[1])
        print("%.1f s: array found in branch %d" % (seconds, found[0]))
        return 0
    if first >= len(ORBITS):
        print("%.1f s: all branches done, no array with this symmetry" % seconds)
    else:
        print("%.1f s: time is up after %d of %d branches" % (seconds, first, len(ORBITS)))
    return 1


if __name__ == "__main__":
    sys.exit(main())
