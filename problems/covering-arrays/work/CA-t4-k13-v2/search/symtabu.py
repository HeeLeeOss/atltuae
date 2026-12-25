"""Tabu search for a covering array CA(32; 4, 13, 2) with a chosen symmetry.

Usage (from the repository root):
    python -I -B problems/covering-arrays/work/CA-t4-k13-v2/search/symtabu.py
        [--steps S] [--low A] [--high B] [--workers W] [--minutes X]
        [--survey N] [--only NAME] [--seed R]

A row is a 13-bit mask. The symmetry g permutes the columns and may swap the
symbols of some of them. Up to renaming, g is given by its cycle lengths, each
marked + or - (a - cycle swaps the symbols once on the way round), so all
choices can be listed. A name such as 6+.3-.3+.1+ is one symmetry; a trailing
/c also asks that the complement of every row is a row.

The array is a union of whole orbits of rows, 32 rows in total, so only one
4-column tuple per orbit of tuples needs to be tested. Each step takes out one
or two random orbits and refills the free rows with the allowed orbits that
cover the most missing tuples (ties at random; what was just taken out is
barred for some steps). A run stops at full coverage or after --steps steps.

The jobs are all symmetries whose group has between --low and --high elements,
shuffled in a fixed order; job number i uses random seed (--seed, i). After
each batch the checkpoint state/symtabu.txt is replaced, and the same settings
continue at the next job; other settings start at job 0. When an array is found
it is recounted from its rows, written to the certificate file, and the search
ends. --survey N runs the first N jobs (0: all), or --only NAME runs that
symmetry with N seeds; both print and write no file.
No array is read from anywhere. Standard library only.
"""

import argparse
import itertools
import math
import multiprocessing
import os
import random
import sys
import time

ROWS, COLS, STRENGTH = 32, 13, 4
ALL = (1 << COLS) - 1
NAME = "CA-t4-k13-v2"
WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(WORK, "state", "symtabu.txt")
CERTIFICATE = os.path.join(WORK, "results", NAME + ".txt")


def partitions(n, largest):
    if n == 0:
        yield ()
    for first in range(min(n, largest), 0, -1):
        for rest in partitions(n - first, first):
            yield (first,) + rest


def order(cycles):
    return math.lcm(*(length * (2 if sign == "-" else 1) for length, sign in cycles))


def symmetries(low, high):
    """Names of all symmetries whose group order is in [low, high]."""
    names = set()
    for lengths in partitions(COLS, COLS):
        for signs in itertools.product("+-", repeat=len(lengths)):
            cycles = sorted(zip(lengths, signs), reverse=True)
            name = ".".join("%d%s" % c for c in cycles)
            size = order(cycles)
            if low <= size <= high:
                names.add(name)
            # the complement is already in the group when some power of g is it
            has_complement = size % 2 == 0 and all(
                sign == "-" and (size // 2 // length) % 2 for length, sign in cycles
            )
            if not has_complement and low <= 2 * size <= high:
                names.add(name + "/c")
    names = sorted(names)
    random.Random(0).shuffle(names)
    return names


def generators(name):
    """Each generator as (image of each column, mask of symbols swapped after)."""
    body, _, complement = name.partition("/")
    image, flip, start = list(range(COLS)), 0, 0
    for item in body.split("."):
        length = int(item[:-1])
        for i in range(length):
            image[start + i] = start + (i + 1) % length
        if item[-1] == "-":
            flip |= 1 << start
        start += length
    if start != COLS:
        sys.exit("the cycle lengths must add up to %d" % COLS)
    result = [(image, flip)]
    if complement:
        result.append((list(range(COLS)), ALL))
    return result


def orbits(items, moves):
    seen, found = set(), []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        orbit = [item]
        for x in orbit:
            for move in moves:
                y = move(x)
                if y not in seen:
                    seen.add(y)
                    orbit.append(y)
        found.append(orbit)
    return found


def prepare(name):
    """(row orbits of at most 32 rows, the tuple orbits each covers, how many)."""

    def mover(image, flip):
        table = [1 << image[c] for c in range(COLS)]

        def move(x):
            return sum(table[c] for c in range(COLS) if x >> c & 1) ^ flip

        return move

    def tuple_mover(image, flip):
        def move(item):
            mask, value = item
            m = v = 0
            for c in range(COLS):
                if mask >> c & 1:
                    bit = 1 << image[c]
                    m |= bit
                    if value >> c & 1:
                        v |= bit
            return m, v ^ (flip & m)

        return move

    gens = generators(name)
    rows = [o for o in orbits(range(1 << COLS), [mover(*g) for g in gens]) if len(o) <= ROWS]
    tuples = []
    for chosen in itertools.combinations(range(COLS), STRENGTH):
        mask = sum(1 << c for c in chosen)
        for bits in itertools.product((0, 1), repeat=STRENGTH):
            tuples.append((mask, sum(b << c for b, c in zip(bits, chosen))))
    classes = orbits(tuples, [tuple_mover(*g) for g in gens])
    index = {item: i for i, orbit in enumerate(classes) for item in orbit}
    masks = [sum(1 << c for c in ch) for ch in itertools.combinations(range(COLS), STRENGTH)]
    covers = []
    for orbit in rows:
        cover = 0
        for m in masks:  # a row orbit meets a tuple orbit as soon as one of its rows does
            cover |= 1 << index[m, orbit[0] & m]
        covers.append(cover)
    return rows, covers, len(classes)


def run(job):
    number, name, steps, seed = job
    rng = random.Random("%s %s" % (seed, number))
    rows, covers, total = prepare(name)
    full = (1 << total) - 1
    everything = 0
    for cover in covers:
        everything |= cover
    if everything != full:
        return number, name, total, None, 0
    sizes = [len(o) for o in rows]
    kinds = {}
    for i, size in enumerate(sizes):
        kinds.setdefault(size, []).append(i)
    barred = {}
    chosen, room = [], ROWS
    best, best_rows, step = total, None, 0
    for step in range(1, steps + 1):
        for _ in range(rng.choice((1, 1, 2))):
            if chosen:
                out = chosen.pop(rng.randrange(len(chosen)))
                room += sizes[out]
                barred[out] = step + rng.randint(1, 8)
        missing = full
        for i in chosen:
            missing &= ~covers[i]
        while True:
            usable = [s for s in kinds if s <= room]
            if not usable:
                break
            # sizes compete by coverage per row, with noise so that all get tried
            top, picks = -1.0, []
            for size in usable:
                weight = (1 + 0.3 * rng.random()) / size
                for i in kinds[size]:
                    if barred.get(i, 0) >= step or i in chosen:
                        continue
                    gain = (covers[i] & missing).bit_count() * weight
                    if gain > top:
                        top, picks = gain, [i]
                    elif gain == top:
                        picks.append(i)
            if not picks:
                break
            pick = rng.choice(picks)
            chosen.append(pick)
            room -= sizes[pick]
            missing &= ~covers[pick]
        left = missing.bit_count()
        if left < best:
            best, best_rows = left, sorted(r for i in chosen for r in rows[i])
        if not left:
            break
    return number, name, best, best_rows, step


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="ascii", newline="\n") as handle:
        handle.write(text)
    os.replace(path + ".tmp", path)


def certificate(rows):
    table = [[r >> c & 1 for c in range(COLS)] for r in rows]
    if len(table) > ROWS:
        sys.exit("internal fault: too many rows")
    table += [table[0]] * (ROWS - len(table))
    for chosen in itertools.combinations(range(COLS), STRENGTH):
        if len({tuple(row[c] for c in chosen) for row in table}) != 2**STRENGTH:
            sys.exit("internal fault: the array found is not a covering array")
    head = "problem: covering-arrays\nstrength: %d\nfactors: %d\nsymbols: 2\nrows: %d\n\n"
    body = "".join(" ".join(map(str, row)) + "\n" for row in table)
    return head % (STRENGTH, COLS, ROWS) + body


def load(settings):
    try:
        with open(STATE, encoding="ascii") as handle:
            fields = dict(line.rstrip("\n").split(": ", 1) for line in handle)
    except FileNotFoundError:
        return 0, 0.0
    if fields["settings"] != settings:
        return 0, 0.0
    return int(fields["next job"]), float(fields["seconds"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=3000)
    parser.add_argument("--low", type=int, default=6)
    parser.add_argument("--high", type=int, default=32)
    parser.add_argument("--workers", type=int, default=os.cpu_count())
    parser.add_argument("--minutes", type=float, default=10)
    parser.add_argument("--survey", type=int)
    parser.add_argument("--only")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    began = time.time()
    settings = "steps=%d low=%d high=%d seed=%d" % (args.steps, args.low, args.high, args.seed)
    if args.only:
        names = [args.only] * (args.survey or 1)
    else:
        names = symmetries(args.low, args.high)
    jobs = [(i, name, args.steps, args.seed) for i, name in enumerate(names)]
    writing = args.survey is None and not args.only
    if not writing and args.survey:
        jobs = jobs[: args.survey]
    print("%s: %d jobs" % (settings, len(jobs)), flush=True)
    start, before = load(settings) if writing else (0, 0.0)
    with multiprocessing.Pool(args.workers) as pool:
        while start < len(jobs):
            batch = jobs[start : start + args.workers]
            found = None
            for number, name, left, rows, used in pool.imap(run, batch):
                print("job %d %s: %d tuple orbits missing, %d steps" % (number, name, left, used))
                if left == 0 and found is None:
                    found = number, name, rows
            start += len(batch)
            seconds = time.time() - began
            print("jobs to %d, %.1f s" % (start - 1, seconds), flush=True)
            if not writing:
                continue
            if found:
                write(CERTIFICATE, certificate(found[2]))
                print("certificate from job %d, symmetry %s" % found[:2])
            write(
                STATE,
                "settings: %s\nnext job: %d\nseconds: %.1f\nfound: %s\n"
                % (settings, start, before + seconds, "job %d %s" % found[:2] if found else "no"),
            )
            if found or seconds > 60 * args.minutes:
                return


if __name__ == "__main__":
    main()
