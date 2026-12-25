"""Simulated annealing for a covering array CA(33; 3, 6, 3), from a random start.

Usage (from the repository root):
    python -I -B problems/covering-arrays/work/CA-t3-k6-v3/search/anneal.py
        [--symmetry none|swap|shift|all] [--minutes M] [--steps S]
        [--workers W] [--hot T] [--cold T] [--survey N]

The array is a few fixed constant rows plus the images of a starter array under
a group of permutations of the symbols (applied to every cell alike):

    none   33 starter rows, no symmetry
    swap   16 starter rows and their images under 1 <-> 2, plus the row 000000
    shift  11 starter rows and their images under x -> x+1 and x -> x+2 mod 3
    all    5 starter rows and their images under all 6 permutations, plus the
           3 constant rows

Cost: the number of (column triple, class of symbol triples) pairs not covered,
where a class is an orbit of the group (with "none", a single symbol triple);
0 is a covering array. Move: change one random starter cell to another symbol.
The temperature falls geometrically from --hot to --cold over --steps moves.

Every seed is one independent run and repeats exactly for the same settings and
Python version. After each batch of runs the checkpoint state/anneal.txt is
replaced: settings, next seed, time spent, how many runs ended at each cost, and
the lowest-cost full array. Starting again with the same settings continues at
the next seed; other settings start a new count. On cost 0 the full array is
recounted from its rows, written to the certificate file, and the search ends.
No array is read from anywhere except this program's own checkpoint, and that
one is only carried along, never used as a start. --survey N instead runs seeds
0 to N-1, prints how often each cost was reached, and writes nothing. Standard
library only.
"""

import argparse
import itertools
import math
import multiprocessing
import os
import random
import sys
import time

ROWS, COLS, SYMS = 33, 6, 3
NAME = "CA-t3-k6-v3"
FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKPOINT = os.path.join(FOLDER, "state", "anneal.txt")
CERTIFICATE = os.path.join(FOLDER, "results", NAME + ".txt")
TRIPLES = list(itertools.combinations(range(COLS), 3))

# name -> (permutations of the symbols, symbols of the fixed constant rows)
SYMMETRIES = {
    "none": ([(0, 1, 2)], []),
    "swap": ([(0, 1, 2), (0, 2, 1)], [0]),
    "shift": ([(0, 1, 2), (1, 2, 0), (2, 0, 1)], []),
    "all": (list(itertools.permutations(range(SYMS))), [0, 1, 2]),
}


def missing(table):
    """Uncovered (column triple, symbol triple) pairs, counted directly from the rows."""
    return sum(
        SYMS**3 - len({(row[c], row[d], row[e]) for row in table}) for c, d, e in TRIPLES
    )


def expand(symmetry, starter):
    """The full array: the fixed rows, then every image of the starter rows."""
    group, constants = SYMMETRIES[symmetry]
    table = [[a] * COLS for a in constants]
    table += [[perm[a] for a in row] for perm in group for row in starter]
    if len(table) != ROWS:
        raise AssertionError("the full array has %d rows, not %d" % (len(table), ROWS))
    return table


def classes(group):
    """Orbit number of each symbol triple, indexed by 9a + 3b + c."""
    number = {}
    for triple in itertools.product(range(SYMS), repeat=3):
        if triple not in number:
            new = len(set(number.values()))
            for perm in group:
                number[tuple(perm[a] for a in triple)] = new
    return [number[t] for t in itertools.product(range(SYMS), repeat=3)]


def anneal(job):
    """One run: (seed, lowest cost, its full array, moves made)."""
    seed, symmetry, steps, hot, cold = job
    group, constants = SYMMETRIES[symmetry]
    height = (ROWS - len(constants)) // len(group)
    orbit = classes(group)
    rng = random.Random(seed)
    rnd = rng.random
    starter = [[rng.randrange(SYMS) for _ in range(COLS)] for _ in range(height)]
    # count[i][o]: rows (starter and fixed) showing class o in column triple i.
    count = [[0] * (max(orbit) + 1) for _ in TRIPLES]
    for row in starter + [[a] * COLS for a in constants]:
        for i, (c, d, e) in enumerate(TRIPLES):
            count[i][orbit[9 * row[c] + 3 * row[d] + row[e]]] += 1
    # For each column: its triples, as (counts, own weight, other columns and weights).
    uses = [[] for _ in range(COLS)]
    for i, triple in enumerate(TRIPLES):
        weighted = list(zip(triple, (9, 3, 1)))
        for own in weighted:
            (d, wd), (e, we) = [item for item in weighted if item != own]
            uses[own[0]].append((count[i], own[1], d, wd, e, we))
    cost = best = sum(cell.count(0) for cell in count)
    kept = [row[:] for row in starter]
    chunk = 1000
    cooling = (cold / hot) ** (chunk / steps)
    temperature = hot
    for step in range(steps):
        if best == 0:
            return seed, best, expand(symmetry, kept), step
        if step % chunk == 0:
            # accept[delta] for the largest possible rise, one per triple of a column
            accept = [math.exp(-delta / temperature) for delta in range(len(uses[0]) + 1)]
            temperature *= cooling
        row = starter[int(rnd() * height)]
        c = int(rnd() * COLS)
        old = row[c]
        new = (old + 1 + int(rnd() * (SYMS - 1))) % SYMS
        delta = 0
        changes = []
        for cell, weight, d, wd, e, we in uses[c]:
            rest = wd * row[d] + we * row[e]
            leave, enter = orbit[weight * old + rest], orbit[weight * new + rest]
            if leave != enter:
                if cell[leave] == 1:
                    delta += 1
                if cell[enter] == 0:
                    delta -= 1
                changes.append((cell, leave, enter))
        if delta > 0 and rnd() >= accept[delta]:
            continue
        for cell, leave, enter in changes:
            cell[leave] -= 1
            cell[enter] += 1
        row[c] = new
        cost += delta
        if cost < best:
            best = cost
            kept = [line[:] for line in starter]
    return seed, best, expand(symmetry, kept), steps


def replace(path, text):
    """Write a file so that a cut-off launch leaves the old or the new one, never half."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="ascii", newline="\n") as handle:
        handle.write(text)
    os.replace(path + ".tmp", path)


def rows_text(table):
    return "".join(" ".join(map(str, row)) + "\n" for row in table)


def load(settings):
    """(next seed, seconds, {cost: runs}, best cost, best array) for these settings."""
    try:
        with open(CHECKPOINT, encoding="ascii") as handle:
            head, _, body = handle.read().partition("\n\n")
        fields = dict(line.split(": ", 1) for line in head.split("\n"))
        if fields["settings"] == settings:
            ended = dict(map(int, item.split("x")) for item in fields["cost x runs"].split())
            table = [[int(cell) for cell in line.split()] for line in body.splitlines()]
            best = int(fields["best cost"])
            return int(fields["next seed"]), float(fields["seconds"]), ended, best, table
        print("checkpoint is for other settings (%s): starting a new count" % fields["settings"])
    except FileNotFoundError:
        pass
    return 0, 0.0, {}, None, None


def survey(args, settings):
    """Measure the method: how often, and after how many moves, a run reaches 0."""
    begin = time.monotonic()
    jobs = [(s, args.symmetry, args.steps, args.hot, args.cold) for s in range(args.survey)]
    ended, moves = {}, []
    with multiprocessing.Pool(args.workers) as pool:
        for _, cost, table, made in pool.imap_unordered(anneal, jobs):
            if (cost == 0) != (missing(table) == 0):
                raise AssertionError("the running cost disagrees with a direct count")
            ended[cost] = ended.get(cost, 0) + 1
            if cost == 0:
                moves.append(made)
    print("%s, seeds 0 to %d, %d workers" % (settings, args.survey - 1, args.workers))
    print("%.1f s, runs by final cost: %s" % (time.monotonic() - begin, sorted(ended.items())))
    if moves:
        moves.sort()
        middle = moves[len(moves) // 2]
        print("moves to reach 0: least %d, median %d, most %d" % (moves[0], middle, moves[-1]))
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symmetry", choices=sorted(SYMMETRIES), default="none")
    parser.add_argument("--minutes", type=float, default=45.0)
    parser.add_argument("--steps", type=int, default=3_000_000)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--hot", type=float, default=0.7)
    parser.add_argument("--cold", type=float, default=0.12)
    parser.add_argument("--survey", type=int, default=0)
    args = parser.parse_args()
    settings = "symmetry=%s steps=%d hot=%g cold=%g" % (
        args.symmetry, args.steps, args.hot, args.cold,
    )
    if args.survey:
        return survey(args, settings)
    first, spent, ended, best, kept = load(settings)
    print("%s, %d workers, from seed %d" % (settings, args.workers, first), flush=True)
    begin = time.monotonic()
    with multiprocessing.Pool(args.workers) as pool:
        # One batch of seeds at a time, so "next seed" never skips an unfinished run.
        while time.monotonic() - begin < args.minutes * 60:
            batch = range(first, first + args.workers)
            jobs = [(seed, args.symmetry, args.steps, args.hot, args.cold) for seed in batch]
            found = None
            # In seed order, so the certificate does not depend on timing.
            for seed, cost, table, moves in pool.imap(anneal, jobs):
                ended[cost] = ended.get(cost, 0) + 1
                if best is None or cost < best:
                    best, kept = cost, table
                if cost == 0:
                    found = seed, table, moves
                    break
            first = found[0] + 1 if found else batch.stop
            seconds = spent + time.monotonic() - begin
            if found:
                seed, table, moves = found
                if missing(table) != 0:
                    raise AssertionError("the running cost disagrees with a direct count")
                replace(
                    CERTIFICATE,
                    "problem: covering-arrays\nstrength: 3\nfactors: %d\nsymbols: %d\nrows: %d\n\n%s"
                    % (COLS, SYMS, ROWS, rows_text(table)),
                )
            replace(
                CHECKPOINT,
                "settings: %s\nnext seed: %d\nseconds: %.1f\ncost x runs: %s\nbest cost: %d\n\n%s"
                % (
                    settings,
                    first,
                    seconds,
                    " ".join("%dx%d" % item for item in sorted(ended.items())),
                    best,
                    rows_text(kept),
                ),
            )
            print("%.1f s, runs by final cost: %s" % (seconds, sorted(ended.items())), flush=True)
            if found:
                print("found by seed %d after %d moves" % (seed, moves))
                return 0
    print("time is up; the same command continues at seed %d" % first)
    return 1


if __name__ == "__main__":
    sys.exit(main())
