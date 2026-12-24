"""Simulated annealing for a covering array CA(14; 2, 10, 3), from a random start.

Usage (from the repository root):
    python -I -B problems/covering-arrays/work/CA-t2-k10-v3/search/anneal.py
        [--minutes M] [--steps S] [--workers W] [--hot T] [--cold T] [--survey N]

Cost: the number of (column pair, symbol pair) combinations that no row shows;
0 is a covering array. Move: change one random cell to another symbol. The
temperature falls geometrically from --hot to --cold over --steps moves.

Every seed is one independent run and repeats exactly for the same settings
and Python version. After each finished run the checkpoint state/anneal.txt is
replaced: settings, next seed, time spent, how many runs ended at each cost,
and the lowest-cost array. Starting again with the same settings continues at
the next seed; other settings start a new count. On cost 0 the array is
recounted from its rows, written to the certificate file, and the search ends.
No array is read from anywhere except this program's own checkpoint, and that one
is only carried along, never used as a start. --survey N instead runs seeds 0 to
N-1, prints how often each cost was reached, and writes nothing. Standard library
only.
"""

import argparse
import itertools
import math
import multiprocessing
import os
import random
import sys
import time

ROWS, COLS, SYMS = 14, 10, 3
NAME = "CA-t2-k10-v3"
FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKPOINT = os.path.join(FOLDER, "state", "anneal.txt")
CERTIFICATE = os.path.join(FOLDER, "results", NAME + ".txt")


def missing(table):
    """Uncovered combinations, counted directly from the rows."""
    return sum(
        SYMS * SYMS - len({(row[c], row[d]) for row in table})
        for c, d in itertools.combinations(range(COLS), 2)
    )


def anneal(job):
    """One run: (seed, lowest cost, its array, moves made)."""
    seed, steps, hot, cold = job
    rng = random.Random(seed)
    rnd = rng.random
    table = [[rng.randrange(SYMS) for _ in range(COLS)] for _ in range(ROWS)]
    # count[c][a][d][b]: rows with symbol a in column c and b in column d.
    count = [[[[0] * SYMS for _ in range(COLS)] for _ in range(SYMS)] for _ in range(COLS)]
    for row in table:
        for c, d in itertools.permutations(range(COLS), 2):
            count[c][row[c]][d][row[d]] += 1
    others = [[d for d in range(COLS) if d != c] for c in range(COLS)]
    cost = best = missing(table)
    kept = [row[:] for row in table]
    chunk = 1000
    cooling = (cold / hot) ** (chunk / steps)
    temperature = hot
    for step in range(steps):
        if step % chunk == 0:
            # accept[delta] for the largest possible rise, COLS - 1
            accept = [math.exp(-delta / temperature) for delta in range(COLS)]
            temperature *= cooling
        row = table[int(rnd() * ROWS)]
        c = int(rnd() * COLS)
        old = row[c]
        new = (old + 1 + int(rnd() * (SYMS - 1))) % SYMS
        leave, enter = count[c][old], count[c][new]
        delta = 0
        for d in others[c]:
            b = row[d]
            if leave[d][b] == 1:
                delta += 1
            if enter[d][b] == 0:
                delta -= 1
        if delta > 0 and rnd() >= accept[delta]:
            continue
        for d in others[c]:
            b = row[d]
            leave[d][b] -= 1
            enter[d][b] += 1
            back = count[d][b][c]
            back[old] -= 1
            back[new] += 1
        row[c] = new
        cost += delta
        if cost < best:
            best = cost
            kept = [line[:] for line in table]
            if best == 0:
                return seed, best, kept, step + 1
    return seed, best, kept, steps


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
            return int(fields["next seed"]), float(fields["seconds"]), ended, missing(table), table
        print("checkpoint is for other settings (%s): starting a new count" % fields["settings"])
    except FileNotFoundError:
        pass
    return 0, 0.0, {}, None, None


def survey(args, settings):
    """Measure the method: how often, and after how many moves, a run reaches 0."""
    begin = time.monotonic()
    jobs = [(seed, args.steps, args.hot, args.cold) for seed in range(args.survey)]
    ended, moves = {}, []
    with multiprocessing.Pool(args.workers) as pool:
        for _, cost, table, made in pool.imap_unordered(anneal, jobs):
            if cost != missing(table):
                raise AssertionError("the running cost disagrees with a direct count")
            ended[cost] = ended.get(cost, 0) + 1
            if cost == 0:
                moves.append(made)
    print("%s, seeds 0 to %d, %d workers" % (settings, args.survey - 1, args.workers))
    print("%.0f s, runs by final cost: %s" % (time.monotonic() - begin, sorted(ended.items())))
    if moves:
        moves.sort()
        print("moves to reach 0: least %d, median %d, most %d" % (moves[0], moves[len(moves) // 2], moves[-1]))
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--minutes", type=float, default=45.0)
    parser.add_argument("--steps", type=int, default=3_000_000)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--hot", type=float, default=0.7)
    parser.add_argument("--cold", type=float, default=0.12)
    parser.add_argument("--survey", type=int, default=0)
    args = parser.parse_args()
    settings = "steps=%d hot=%g cold=%g" % (args.steps, args.hot, args.cold)
    if args.survey:
        return survey(args, settings)
    first, spent, ended, best, kept = load(settings)
    print("%s, %d workers, from seed %d" % (settings, args.workers, first), flush=True)
    begin = time.monotonic()
    with multiprocessing.Pool(args.workers) as pool:
        # One batch of seeds at a time, so "next seed" never skips an unfinished run.
        while time.monotonic() - begin < args.minutes * 60:
            batch = range(first, first + args.workers)
            jobs = [(seed, args.steps, args.hot, args.cold) for seed in batch]
            found = None
            for seed, cost, table, moves in pool.imap_unordered(anneal, jobs):
                ended[cost] = ended.get(cost, 0) + 1
                if best is None or cost < best:
                    best, kept = cost, table
                if cost == 0:
                    found = seed, table, moves
                    break
            first = batch.stop
            seconds = spent + time.monotonic() - begin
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
            print("%.0f s, runs by final cost: %s" % (seconds, sorted(ended.items())), flush=True)
            if found:
                seed, table, moves = found
                if missing(table) != 0:
                    raise AssertionError("the running cost disagrees with a direct count")
                replace(
                    CERTIFICATE,
                    "problem: covering-arrays\nstrength: 2\nfactors: %d\nsymbols: %d\nrows: %d\n\n%s"
                    % (COLS, SYMS, ROWS, rows_text(table)),
                )
                print("found by seed %d after %d moves" % (seed, moves))
                return 0
    print("time is up; the same command continues at seed %d" % first)
    return 1


if __name__ == "__main__":
    sys.exit(main())
