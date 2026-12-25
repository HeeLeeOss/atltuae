"""Simulated annealing for covering arrays CA(rows; 2, cols, 4), plain or with a forced symmetry.

Usage (from the repository root):
    python -I -B problems/covering-arrays/work/CA-t2-k9-v4/search/anneal.py
        [--rows N] [--cols K] [--columns SPEC] [--cycles SPEC]
        [--minutes M] [--steps S] [--workers W] [--hot T] [--cold T] [--survey N] [--types P [--top N]]

Cost: the number of (column pair, symbol pair) combinations no row shows. Move: give one free cell
another symbol, together with its images under the symmetry. The temperature falls geometrically.

A symmetry g permutes rows, columns and the symbols inside each column. Up to renaming it is:
  --columns  cycles of columns, each LENGTH followed by a twist letter: the symbol permutation
             picked up on going once round the cycle. i = identity, s = (0 1), d = (0 1)(2 3),
             t = (0 1 2), f = (0 1 2 3). For example 3i,3i,3i or 2i,2i,2i,2i,1s. Default: 1i each.
  --cycles   row cycles as LENGTHxCOUNT, for example 3x7 or 2x10,1x1. Default: 1xROWS.

Without --survey, runs are done in batches of seeds and state/anneal-<settings>.txt is replaced after
each batch (next seed, time, runs by final cost, lowest-cost array). The same command goes on from
there. Cost 0 with 9 columns and at most 22 rows is recounted and written to the certificate file,
if that has fewer rows than the file already there. --survey N runs seeds 0 to N-1 and only prints.
--types P surveys every symmetry type of prime order P (2 or 3) for the given size, and
--top N repeats the N types with the lowest costs with new seeds and ten times the moves.
Standard library only.
"""

import argparse
import itertools
import math
import multiprocessing
import os
import random
import sys
import time

SYMS = 4
NAME = "CA-t2-k9-v4"
FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(FOLDER, "state")
CERTIFICATE = os.path.join(FOLDER, "results", NAME + ".txt")
TWIST = {"i": (0, 1, 2, 3), "s": (1, 0, 2, 3), "d": (1, 0, 3, 2), "t": (1, 2, 0, 3), "f": (1, 2, 3, 0)}


def missing(table):
    """Uncovered combinations, counted directly from the rows."""
    cols = len(table[0])
    return sum(
        SYMS * SYMS - len({(row[c], row[d]) for row in table})
        for c, d in itertools.combinations(range(cols), 2)
    )


def variables(rows, cols, columns, cycles):
    """Free cells under the symmetry: [(cells, choices)], a choice being the symbols of the cells.

    None if some cell cannot be filled, so that the symmetry type is impossible.
    """
    col_next, col_map = [], []
    for item in columns.split(","):
        length, twist = int(item[:-1]), TWIST[item[-1]]
        start = len(col_next)
        for i in range(length):
            last = i == length - 1
            col_next.append(start if last else start + i + 1)
            col_map.append(twist if last else TWIST["i"])
    row_next = []
    for item in cycles.split(","):
        length, count = map(int, item.split("x"))
        for _ in range(count):
            start = len(row_next)
            row_next.extend(start + (i + 1) % length for i in range(length))
    if len(col_next) != cols or len(row_next) != rows:
        raise SystemExit("the symmetry does not fit the array size")
    done, out = set(), []
    for cell in itertools.product(range(rows), range(cols)):
        if cell in done:
            continue
        cells, words = [], [[a] for a in range(SYMS)]
        r, c = cell
        while True:
            cells.append((r, c))
            for word in words:
                word.append(col_map[c][word[-1]])
            r, c = row_next[r], col_next[c]
            if (r, c) == cell:
                break
        done.update(cells)
        choices = [tuple(word[:-1]) for word in words if word[-1] == word[0]]
        if not choices:
            return None
        out.append((cells, choices))
    return out


def anneal(job, start=None):
    """One run, from a random array or from start: (seed, lowest cost, its array, moves made)."""
    seed, rows, cols, columns, cycles, steps, hot, cold = job
    rng = random.Random(seed)
    rnd = rng.random
    free = variables(rows, cols, columns, cycles)
    # Entries are stored as column * SYMS + symbol; count[x][y] = rows showing entries x and y.
    table = [[0] * cols for _ in range(rows)]
    moves = []
    for cells, choices in free:
        for (r, c), a in zip(cells, rng.choice(choices)):
            table[r][c] = c * SYMS + a
        if len(choices) > 1:
            moves.append(
                (cells[0], len(choices), [[(r, c, c * SYMS + a) for (r, c), a in zip(cells, w)] for w in choices])
            )
    if start:
        table = [[c * SYMS + a for c, a in enumerate(row)] for row in start]
    count = [[0] * (cols * SYMS) for _ in range(cols * SYMS)]
    for row in table:
        for x, y in itertools.permutations(row, 2):
            count[x][y] += 1
    plain = lambda: [[x % SYMS for x in row] for row in table]
    others = [[d for d in range(cols) if d != c] for c in range(cols)]
    cost = best = missing(plain())
    kept = plain()
    size = len(moves)
    single = all(len(cells) == 1 for cells, _ in free)
    chunk = 1000
    cooling = (cold / hot) ** (chunk / steps)
    temperature = hot
    for step in range(steps):
        if step % chunk == 0:
            accept = [math.exp(-delta / temperature) for delta in range(rows * cols * cols)]
            temperature *= cooling
        (r, c), options, words = moves[int(rnd() * size)]
        row = table[r]
        old = row[c]
        if single:
            new = c * SYMS + (old + 1 + int(rnd() * 3)) % SYMS
            leave, enter = count[old], count[new]
            delta = 0
            for d in others[c]:
                y = row[d]
                if leave[y] == 1:
                    delta += 1
                if enter[y] == 0:
                    delta -= 1
            if delta > 0 and rnd() >= accept[delta]:
                continue
            for d in others[c]:
                y = row[d]
                leave[y] -= 1
                enter[y] += 1
                back = count[y]
                back[old] -= 1
                back[new] += 1
            row[c] = new
        else:
            word = words[int(rnd() * options)]
            if word[0][2] == old:
                continue
            undo = []
            delta = 0
            for r, c, new in word:
                row = table[r]
                old = row[c]
                undo.append((r, c, old))
                leave, enter = count[old], count[new]
                for d in others[c]:
                    y = row[d]
                    if leave[y] == 1:
                        delta += 1
                    leave[y] -= 1
                    if enter[y] == 0:
                        delta -= 1
                    enter[y] += 1
                    back = count[y]
                    back[old] -= 1
                    back[new] += 1
                row[c] = new
            if delta > 0 and rnd() >= accept[delta]:
                for r, c, new in reversed(undo):
                    row = table[r]
                    old = row[c]
                    leave, enter = count[old], count[new]
                    for d in others[c]:
                        y = row[d]
                        leave[y] -= 1
                        enter[y] += 1
                        back = count[y]
                        back[old] -= 1
                        back[new] += 1
                    row[c] = new
                continue
        cost += delta
        if cost < best:
            best = cost
            kept = plain()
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


def certify(table):
    """Write the certificate if it is valid, has 9 columns and beats the file already there."""
    if missing(table) != 0:
        raise AssertionError("the running cost disagrees with a direct count")
    rows, cols = len(table), len(table[0])
    if cols != 9:
        return
    try:
        with open(CERTIFICATE, encoding="ascii") as handle:
            if int(handle.read().split("rows: ")[1].split()[0]) <= rows:
                return
    except FileNotFoundError:
        pass
    replace(
        CERTIFICATE,
        "problem: covering-arrays\nstrength: 2\nfactors: %d\nsymbols: %d\nrows: %d\n\n%s"
        % (cols, SYMS, rows, rows_text(table)),
    )
    print("wrote %s with %d rows" % (CERTIFICATE, rows), flush=True)


def load(path, settings):
    """(next seed, seconds, {cost: runs}, best cost, best array)."""
    try:
        with open(path, encoding="ascii") as handle:
            head, _, body = handle.read().partition("\n\n")
    except FileNotFoundError:
        return 0, 0.0, {}, None, None
    fields = dict(line.split(": ", 1) for line in head.split("\n"))
    if fields["settings"] != settings:
        raise SystemExit("the checkpoint is for other settings")
    ended = dict(map(int, item.split("x")) for item in fields["cost x runs"].split())
    table = [[int(cell) for cell in line.split()] for line in body.splitlines()]
    return int(fields["next seed"]), float(fields["seconds"]), ended, missing(table), table


def column_types(cols, prime):
    """Every column part of a symmetry of prime order 2 or 3, up to renaming."""
    twists = "isd" if prime == 2 else "it"
    for big in range(cols // prime + 1):
        for fixed in itertools.combinations_with_replacement(twists, cols - prime * big):
            if big or set(fixed) != {"i"}:
                yield ",".join(["%di" % prime] * big + ["1" + w for w in fixed])


def types(args):
    """Survey every symmetry type of one prime order, lowest costs first."""
    begin = time.monotonic()
    p, jobs, skipped, seeds = args.types, [], 0, args.survey or 24
    for columns in column_types(args.cols, p):
        for moved in range(1, args.rows // p + 1):
            still = args.rows - p * moved
            cycles = "%dx%d" % (p, moved) + (",1x%d" % still if still else "")
            if variables(args.rows, args.cols, columns, cycles) is None:
                skipped += 1
                continue
            for seed in range(seeds):
                jobs.append((seed, args.rows, args.cols, columns, cycles, args.steps, args.hot, args.cold))
    print("%d types tried, %d impossible" % (len(jobs) // seeds, skipped), flush=True)
    found = {}
    with multiprocessing.Pool(args.workers) as pool:
        for job, out in zip(jobs, pool.imap(anneal, jobs)):
            if out[1] == 0:
                certify(out[2])
            found.setdefault((job[3], job[4]), []).append(out[1])
        if args.top:
            # Second stage: new seeds and ten times the moves for the types with the lowest costs.
            print("first stage: %.0f s" % (time.monotonic() - begin), flush=True)
            leading = sorted(found, key=lambda key: sorted(found[key]))[: args.top]
            jobs = [(1000 + s, args.rows, args.cols, *key, args.steps * 10, args.hot, args.cold)
                    for key in leading for s in range(seeds)]
            found = {}
            for job, out in zip(jobs, pool.imap(anneal, jobs)):
                if out[1] == 0:
                    certify(out[2])
                found.setdefault((job[3], job[4]), []).append(out[1])
    for (columns, cycles), costs in sorted(found.items(), key=lambda item: sorted(item[1])):
        print(columns, cycles, "lowest %d, median %d, at 0: %d of %d"
              % (min(costs), sorted(costs)[len(costs) // 2], costs.count(0), len(costs)))
    print("%.0f s" % (time.monotonic() - begin))
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=21)
    parser.add_argument("--cols", type=int, default=9)
    parser.add_argument("--columns")
    parser.add_argument("--cycles")
    parser.add_argument("--minutes", type=float, default=10.0)
    parser.add_argument("--steps", type=int, default=3_000_000)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--hot", type=float, default=0.7)
    parser.add_argument("--cold", type=float, default=0.12)
    parser.add_argument("--survey", type=int, default=0)
    parser.add_argument("--types", type=int, default=0, choices=[0, 2, 3])
    parser.add_argument("--top", type=int, default=0)
    args = parser.parse_args()
    if args.types:
        return types(args)
    columns = args.columns or ",".join(["1i"] * args.cols)
    cycles = args.cycles or "1x%d" % args.rows
    if variables(args.rows, args.cols, columns, cycles) is None:
        raise SystemExit("impossible symmetry type")
    settings = "rows=%d cols=%d columns=%s cycles=%s steps=%d hot=%g cold=%g" % (
        args.rows, args.cols, columns, cycles, args.steps, args.hot, args.cold)
    label = "" if args.columns is None else "-%s-%s" % (columns.replace(",", "_"), cycles.replace(",", "_"))
    path = os.path.join(STATE, "anneal-%dx%d%s-%d-%g-%g.txt" % (
        args.rows, args.cols, label, args.steps, args.hot, args.cold))
    first, spent, ended, best, kept = (0, 0.0, {}, None, None) if args.survey else load(path, settings)
    print("%s, %d workers, from seed %d" % (settings, args.workers, first), flush=True)
    begin = time.monotonic()
    with multiprocessing.Pool(args.workers) as pool:
        # One batch of seeds at a time, so "next seed" never skips an unfinished run.
        while time.monotonic() - begin < args.minutes * 60:
            batch = range(first, first + (args.survey or args.workers * 4))
            jobs = [(s, args.rows, args.cols, columns, cycles, args.steps, args.hot, args.cold) for s in batch]
            for seed, cost, table, made in pool.imap_unordered(anneal, jobs):
                if cost != missing(table):
                    raise AssertionError("the running cost disagrees with a direct count")
                ended[cost] = ended.get(cost, 0) + 1
                if best is None or cost < best:
                    best, kept = cost, table
                    print("seed %d reached cost %d (%d moves)" % (seed, cost, made), flush=True)
                if cost == 0 and not args.survey:
                    certify(table)
            first = batch.stop
            seconds = spent + time.monotonic() - begin
            print("%.0f s, runs by final cost: %s" % (seconds, sorted(ended.items())), flush=True)
            if args.survey:
                return 0
            replace(path, "settings: %s\nnext seed: %d\nseconds: %.1f\ncost x runs: %s\nbest cost: %d\n\n%s" % (
                settings, first, seconds, " ".join("%dx%d" % item for item in sorted(ended.items())), best,
                rows_text(kept)))
            if best == 0 and args.cols == 9:
                return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
