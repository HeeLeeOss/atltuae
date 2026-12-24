"""Simulated annealing for a covering array CA(15; 2, 20, 3) with a chosen symmetry.

Usage (from the repository root):
    python -I -B problems/covering-arrays/work/CA-t2-k20-v3/search/anneal.py
        [--order M] [--twist T] [--minutes X] [--steps S] [--workers W]
        [--hot T] [--cold T] [--survey N]

Symmetry: a map g of order M rotates the rows in 15 // M cycles of length M
(the 15 % M rows left over stay put) and adds T to every symbol (mod 3; T = 1
needs M divisible by 3). The columns are 20 // M full orbits v, gv, g^2 v, ...
and 20 % M columns that g leaves unchanged. Only one base column per orbit is
free. --order 1 is no symmetry at all: plain annealing of the whole array.

Cost: for each pair of orbits (and each orbit with itself), the number of symbol
pairs not shown between the base column and the other columns, one per class of
column pairs. It is 0 exactly for a covering array. Move: change one random
cell of a base column (for an unchanged column, one whole row cycle). The
temperature falls geometrically from --hot to --cold over --steps moves.

Every seed is one independent run and repeats exactly for the same settings
and Python version. After each batch of seeds the checkpoint state/anneal.txt is
replaced: settings, next seed, time spent, how many runs ended at each cost.
Starting again with the same settings continues at the next seed; other settings
start a new count. On cost 0 the full array is recounted from its rows, written
to the certificate file, and the search ends. No array is read from anywhere.
--survey N instead runs seeds 0 to N-1, prints how often each cost was reached,
and writes nothing. Standard library only.
"""

import argparse
import itertools
import math
import multiprocessing
import os
import random
import sys
import time

ROWS, COLS, SYMS = 15, 20, 3
NAME = "CA-t2-k20-v3"
FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKPOINT = os.path.join(FOLDER, "state", "anneal.txt")
CERTIFICATE = os.path.join(FOLDER, "results", NAME + ".txt")


def missing(table):
    """Uncovered combinations, counted directly from the rows."""
    return sum(
        SYMS * SYMS - len({(row[c], row[d]) for row in table})
        for c, d in itertools.combinations(range(COLS), 2)
    )


def image(column, order, twist, times):
    """g applied `times` times to a column (a list of 15 symbols)."""
    moved = ROWS // order * order
    out = [0] * ROWS
    for r, symbol in enumerate(column):
        to = r // order * order + (r + times) % order if r < moved else r
        # r % order == (r - start of its cycle), because cycles start at multiples of order
        out[to] = (symbol + twist * times) % SYMS
    return out


def masks(column):
    """For each symbol, the set of rows that show it, as a bit mask."""
    out = [0] * SYMS
    for r, symbol in enumerate(column):
        out[symbol] |= 1 << r
    return tuple(out)


def gap(left, others, limit):
    """Symbol pairs not shown between one column and several; stops above limit."""
    a, b, c = left
    total = 0
    for x, y, z in others:
        if not (a & x and a & y and a & z and b & x and b & y and b & z and c & x and c & y and c & z):
            total += (
                (not a & x) + (not a & y) + (not a & z)
                + (not b & x) + (not b & y) + (not b & z)
                + (not c & x) + (not c & y) + (not c & z)
            )
            if total > limit:
                break
    return total


def anneal(job):
    """One run: (seed, lowest cost, full array at the end if cost 0 else None, moves made)."""
    seed, order, twist, steps, hot, cold = job
    rng = random.Random(seed)
    rnd = rng.random
    full, fixed = divmod(COLS, order)
    count = full + fixed
    cycles = ROWS // order
    start = cycles * order

    def unchanged(cycle, symbol):
        return [(symbol + twist * i) % SYMS for i in range(order)]

    base = [[rng.randrange(SYMS) for _ in range(ROWS)] for _ in range(full)]
    for _ in range(fixed):
        column = []
        for cycle in range(cycles):
            column += unchanged(cycle, rng.randrange(SYMS))
        base.append(column + [rng.randrange(SYMS) for _ in range(ROWS - start)])

    def orbit(j, column):
        return [masks(image(column, order, twist, s)) for s in range(order if j < full else 1)]

    half = order // 2 + 1
    orbits = [orbit(j, base[j]) for j in range(count)]
    big = 10**9

    def pair(j, mine, i):
        # Compare one column of one orbit with all of the other; an unchanged
        # column sees every column of a full orbit alike, so one is enough.
        theirs = orbits[i]
        if j >= full:
            return gap(mine[0], theirs[:1], big)
        return gap(mine[0], theirs, big)

    link = [[0] * count for _ in range(count)]
    for j in range(count):
        for i in range(count):
            link[j][i] = gap(orbits[j][0], orbits[j][1:half], big) if i == j else pair(j, orbits[j], i)
    cost = best = sum(link[j][i] for j in range(count) for i in range(j + 1))
    chunk = 1000
    cooling = (cold / hot) ** (chunk / steps)
    temperature = hot / cooling
    for step in range(steps):
        if step % chunk == 0:
            temperature *= cooling
        j = int(rnd() * count)
        r = int(rnd() * ROWS)
        old = base[j]
        new = old[:]
        up = 1 + int(rnd() * (SYMS - 1))
        if j >= full and r < start:
            low = r // order * order
            for q in range(low, low + order):
                new[q] = (new[q] + up) % SYMS
        else:
            new[r] = (new[r] + up) % SYMS
        now = link[j]
        before = sum(now)
        # Drawing the threshold first lets a hopeless move stop early.
        limit = before - temperature * math.log(1.0 - rnd())
        if order == 1:
            mine = [masks(new)]
        else:
            mine = orbit(j, new)
        head = mine[0]
        fresh = [0] * count
        total = fresh[j] = gap(head, mine[1:half], limit)
        if total > limit:
            continue
        for i in range(count):
            if i != j:
                theirs = orbits[i]
                part = gap(head, theirs[:1] if j >= full else theirs, limit - total)
                fresh[i] = part
                total += part
                if total > limit:
                    break
        else:
            base[j] = new
            orbits[j] = mine
            link[j] = fresh
            for i in range(count):
                link[i][j] = fresh[i]
            cost += total - before
            if cost < best:
                best = cost
                if best == 0:
                    columns = []
                    for q in range(count):
                        for s in range(order if q < full else 1):
                            columns.append(image(base[q], order, twist, s))
                    return seed, 0, [list(row) for row in zip(*columns)], step + 1
    return seed, best, None, steps


def replace(path, text):
    """Write a file so that a cut-off launch leaves the old or the new one, never half."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="ascii", newline="\n") as handle:
        handle.write(text)
    os.replace(path + ".tmp", path)


def load(settings):
    """(next seed, seconds, {cost: runs}) for these settings."""
    try:
        with open(CHECKPOINT, encoding="ascii") as handle:
            fields = dict(line.split(": ", 1) for line in handle.read().splitlines())
        if fields["settings"] == settings:
            ended = dict(map(int, item.split("x")) for item in fields["cost x runs"].split())
            return int(fields["next seed"]), float(fields["seconds"]), ended
        print("checkpoint is for other settings (%s): starting a new count" % fields["settings"])
    except FileNotFoundError:
        pass
    return 0, 0.0, {}


def survey(args, settings, job):
    """Measure the method: how often, and after how many moves, a run reaches 0."""
    begin = time.monotonic()
    ended, moves = {}, []
    with multiprocessing.Pool(args.workers) as pool:
        for _, cost, table, made in pool.imap_unordered(anneal, map(job, range(args.survey))):
            ended[cost] = ended.get(cost, 0) + 1
            if cost == 0:
                if missing(table) != 0:
                    raise AssertionError("the running cost disagrees with a direct count")
                moves.append(made)
    print("%s, seeds 0 to %d, %d workers" % (settings, args.survey - 1, args.workers))
    print("%.0f s, runs by lowest cost: %s" % (time.monotonic() - begin, sorted(ended.items())))
    if moves:
        moves.sort()
        print("moves to reach 0: least %d, median %d, most %d" % (moves[0], moves[len(moves) // 2], moves[-1]))
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--order", type=int, default=5)
    parser.add_argument("--twist", type=int, default=0, choices=range(SYMS))
    parser.add_argument("--minutes", type=float, default=45.0)
    parser.add_argument("--steps", type=int, default=300_000)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--hot", type=float, default=0.7)
    parser.add_argument("--cold", type=float, default=0.12)
    parser.add_argument("--survey", type=int, default=0)
    args = parser.parse_args()
    if not 1 <= args.order <= ROWS or args.twist * args.order % SYMS:
        parser.error("--order must be 1 to 15, and divisible by 3 with --twist")
    settings = "order=%d twist=%d steps=%d hot=%g cold=%g" % (
        args.order, args.twist, args.steps, args.hot, args.cold)

    def job(seed):
        return seed, args.order, args.twist, args.steps, args.hot, args.cold

    if args.survey:
        return survey(args, settings, job)
    first, spent, ended = load(settings)
    print("%s, %d workers, from seed %d" % (settings, args.workers, first), flush=True)
    begin = time.monotonic()
    with multiprocessing.Pool(args.workers) as pool:
        # One batch of seeds at a time, so "next seed" never skips an unfinished run.
        while time.monotonic() - begin < args.minutes * 60:
            found = None
            # imap keeps seed order, so the lowest successful seed of the batch is used.
            for seed, cost, table, moves in pool.imap(anneal, map(job, range(first, first + args.workers))):
                ended[cost] = ended.get(cost, 0) + 1
                if cost == 0 and found is None:
                    found = seed, table, moves
            first += args.workers
            seconds = spent + time.monotonic() - begin
            if found:
                seed, table, moves = found
                if missing(table) != 0:
                    raise AssertionError("the running cost disagrees with a direct count")
                body = "".join(" ".join(map(str, row)) + "\n" for row in table)
                replace(
                    CERTIFICATE,
                    "problem: covering-arrays\nstrength: 2\nfactors: %d\nsymbols: %d\nrows: %d\n\n%s"
                    % (COLS, SYMS, ROWS, body),
                )
            replace(
                CHECKPOINT,
                "settings: %s\nnext seed: %d\nseconds: %.1f\ncost x runs: %s\n"
                % (settings, first, seconds, " ".join("%dx%d" % item for item in sorted(ended.items()))),
            )
            print("%.0f s, runs by lowest cost: %s" % (seconds, sorted(ended.items())), flush=True)
            if found:
                print("found by seed %d after %d moves" % (seed, moves))
                return 0
    print("time is up; the same command continues at seed %d" % first)
    return 1


if __name__ == "__main__":
    sys.exit(main())
