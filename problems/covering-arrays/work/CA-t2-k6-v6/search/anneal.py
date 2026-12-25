"""Simulated annealing for a covering array CA(41; 2, 6, 6) with a chosen symmetry.

Usage (from the repository root):
    python -I -B problems/covering-arrays/work/CA-t2-k6-v6/search/anneal.py
        [--symbols P] [--columns Q] [--minutes X] [--steps S] [--workers W]
        [--hot T] [--cold T] [--survey N]

Symmetry: a map g sends a row r to the row r' with r'[Q[c]] = P[r[c]]. P and Q
are permutations of 0 to 5, written as six digits (P = 123405 adds 1 mod 5 to
the symbols 0 to 4 and keeps 5). With M the order of g, the 41 rows are 41 // M
full orbits (one free base row each) and 41 % M rows that g leaves unchanged.
P = Q = 012345 is no symmetry at all: plain annealing of the whole array.

Cost: the number of classes, under g, of (column pair, symbol pair) combinations
that no row shows. It is 0 exactly for a covering array, but costs under
different symmetries are not on one scale. Move: change one random cell of a
base row, or swap an unchanged row for another one. The temperature falls
geometrically from --hot to --cold over --steps moves.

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

ROWS, COLS, SYMS = 41, 6, 6
NAME = "CA-t2-k6-v6"
FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKPOINT = os.path.join(FOLDER, "state", "anneal.txt")
CERTIFICATE = os.path.join(FOLDER, "results", NAME + ".txt")


def missing(table):
    """Uncovered combinations, counted directly from the rows."""
    return sum(
        SYMS * SYMS - len({(row[c], row[d]) for row in table})
        for c, d in itertools.combinations(range(COLS), 2)
    )


def image(row, symbols, columns):
    """The map g applied to one row."""
    out = [0] * COLS
    for c, symbol in enumerate(row):
        out[columns[c]] = symbols[symbol]
    return tuple(out)


def order_of(symbols, columns):
    """The least M with g^M = identity."""
    s, c, m = symbols, columns, 1
    while s != tuple(range(SYMS)) or c != tuple(range(COLS)):
        s = tuple(symbols[x] for x in s)
        c = tuple(columns[x] for x in c)
        m += 1
    return m


def classes(symbols, columns):
    """ident[c][a][d][b]: number of the class of 'a in column c, b in column d'; and how many."""
    ident = [[[[-1] * SYMS for _ in range(COLS)] for _ in range(SYMS)] for _ in range(COLS)]
    count = 0
    for c, d in itertools.permutations(range(COLS), 2):
        for a, b in itertools.product(range(SYMS), repeat=2):
            if ident[c][a][d][b] < 0:
                while ident[c][a][d][b] < 0:
                    ident[c][a][d][b] = ident[d][b][c][a] = count
                    c, a, d, b = columns[c], symbols[a], columns[d], symbols[b]
                count += 1
    return ident, count


def unchanged_rows(symbols, columns):
    return [
        row for row in itertools.product(range(SYMS), repeat=COLS)
        if image(row, symbols, columns) == row
    ]


def anneal(job):
    """One run: (seed, lowest cost, full array if cost 0 else None, moves made)."""
    seed, symbols, columns, steps, hot, cold = job
    rng = random.Random(seed)
    rnd = rng.random
    order = order_of(symbols, columns)
    full, fixed = divmod(ROWS, order)
    unchanged = unchanged_rows(symbols, columns) if fixed else []
    ident, total = classes(symbols, columns)
    pairs = list(itertools.combinations(range(COLS), 2))
    others = [[d for d in range(COLS) if d != c] for c in range(COLS)]
    base = [[rng.randrange(SYMS) for _ in range(COLS)] for _ in range(full)]
    base += [list(rng.choice(unchanged)) for _ in range(fixed)]
    count = [0] * total

    def touched(row):
        return [ident[c][row[c]][d][row[d]] for c, d in pairs]

    for row in base:
        for k in touched(row):
            count[k] += 1
    cost = best = count.count(0)
    chunk = 1000
    cooling = (cold / hot) ** (chunk / steps)
    temperature = hot / cooling
    for step in range(steps):
        if step % chunk == 0:
            temperature *= cooling
        j = int(rnd() * (full + fixed))
        row = base[j]
        if j < full:
            c = int(rnd() * COLS)
            old = row[c]
            new = (old + 1 + int(rnd() * (SYMS - 1))) % SYMS
            before, after = ident[c][old], ident[c][new]
            leave = [before[d][row[d]] for d in others[c]]
            enter = [after[d][row[d]] for d in others[c]]
        else:
            swap = list(unchanged[int(rnd() * len(unchanged))])
            leave, enter = touched(row), touched(swap)
        delta = 0
        for k in leave:
            count[k] -= 1
            if count[k] == 0:
                delta += 1
        for k in enter:
            if count[k] == 0:
                delta -= 1
            count[k] += 1
        if delta > 0 and rnd() >= math.exp(-delta / temperature):
            for k in enter:
                count[k] -= 1
            for k in leave:
                count[k] += 1
            continue
        if j < full:
            row[c] = new
        else:
            base[j] = swap
        cost += delta
        if cost < best:
            best = cost
            if best == 0:
                table = []
                for q, row in enumerate(base):
                    row = tuple(row)
                    for _ in range(order if q < full else 1):
                        table.append(row)
                        row = image(row, symbols, columns)
                return seed, 0, table, step + 1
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
                if len(table) != ROWS or missing(table) != 0:
                    raise AssertionError("the running cost disagrees with a direct count")
                moves.append(made)
    print("%s, seeds 0 to %d, %d workers" % (settings, args.survey - 1, args.workers))
    print("%.0f s, runs by lowest cost: %s" % (time.monotonic() - begin, sorted(ended.items())))
    if moves:
        moves.sort()
        print("moves to reach 0: least %d, median %d, most %d" % (moves[0], moves[len(moves) // 2], moves[-1]))
    return 0


def permutation(text):
    if sorted(text) != list("012345"):
        raise argparse.ArgumentTypeError("must be a permutation of 012345")
    return tuple(map(int, text))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbols", type=permutation, default="123405")
    parser.add_argument("--columns", type=permutation, default="012345")
    parser.add_argument("--minutes", type=float, default=45.0)
    parser.add_argument("--steps", type=int, default=300_000)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--hot", type=float, default=0.7)
    parser.add_argument("--cold", type=float, default=0.12)
    parser.add_argument("--survey", type=int, default=0)
    args = parser.parse_args()
    fixed = ROWS % order_of(args.symbols, args.columns)
    if fixed and not unchanged_rows(args.symbols, args.columns):
        parser.error("this symmetry leaves no row unchanged, and %d are needed" % fixed)
    settings = "symbols=%s columns=%s steps=%d hot=%g cold=%g" % (
        "".join(map(str, args.symbols)), "".join(map(str, args.columns)),
        args.steps, args.hot, args.cold)

    def job(seed):
        return seed, args.symbols, args.columns, args.steps, args.hot, args.cold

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
                if len(table) != ROWS or missing(table) != 0:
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
