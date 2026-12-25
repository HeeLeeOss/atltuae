"""Tests extend.py: python -I -B .../search/selftest.py

1. Against brute force over all 4^9 colourings, on small random tables with a relaxed row count.
2. A column removed from a covering array must be found again (up to renaming symbols).
"""
import itertools
import multiprocessing
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anneal
import extend


def named(column):
    names = {}
    return tuple(names.setdefault(a, len(names)) for a in column)


def refind(seed):
    """Remove each column of a CA(22; 2, 9, 4) or CA(21; 2, 7, 4) in turn; count the ones found again."""
    if seed % 2:
        spec, cycles, rows, cols, steps = ",".join(["1i"] * 7), "1x21", 21, 7, 3_000_000
    else:
        spec, cycles, rows, cols, steps = ",".join(["1s"] * 9), "2x9,1x4", 22, 9, 400_000
    _, cost, table, _ = anneal.anneal((seed, rows, cols, spec, cycles, steps, 0.7, 0.12))
    if cost:
        return rows, 0, 0, 0
    hits = wide = 0
    for c in range(cols):
        rest = [row[:c] + row[c + 1:] for row in table]
        found = extend.extensions(rest)
        hits += named(row[c] for row in table) in found
        wide += len(extend.largest(found)) >= 1
    return rows, cols, hits, wide


def brute(seed):
    """Two columns, 17 rows holding every pair: compare with a filter over all colourings of them."""
    rng = random.Random(seed)
    pairs = list(itertools.product(range(4), repeat=2)) + [(rng.randrange(4), rng.randrange(4))]
    rng.shuffle(pairs)
    table = [list(p) for p in pairs]
    groups = [[r for r in range(17) if table[r][c] == a] for c in range(2) for a in range(4)]
    want = set()
    # Colour the four groups of the first column independently, then filter on the second.
    options = [[w for w in itertools.product(range(4), repeat=len(g)) if len(set(w)) == 4] for g in groups[:4]]
    for words in itertools.product(*options):
        colour = [0] * 17
        for g, w in zip(groups, words):
            for r, a in zip(g, w):
                colour[r] = a
        if all(len({colour[r] for r in g}) == 4 for g in groups[4:]):
            want.add(named(colour))
    got = extend.extensions(table)
    return len(got) == len(set(got)) and set(got) == want, len(want)


if __name__ == "__main__":
    with multiprocessing.Pool(min(12, os.cpu_count() or 1)) as pool:
        exact = pool.map_async(brute, range(4), 1)
        again = pool.map(refind, range(12), 1)
        exact = exact.get()
    print("brute force agrees:", exact)
    print("(rows, columns removed, found again, extendable):", again)
    ok = all(a for a, _ in exact) and all(k == h == w for _, k, h, w in again) and any(k for _, k, _, _ in again)
    print("OK" if ok else "FAILED")
    sys.exit(0 if ok else 1)
