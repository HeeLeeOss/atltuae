"""Exhaustive search for a CA(45; 3, 14, 3) with prescribed symmetry.

Usage, from the repository root:
    python -I -B problems/covering-arrays/work/CA-t3-k14-v3/search/starter.py [--fresh]

Shape searched: 45 = 3 + 6 * 7. The array is the 3 constant rows plus the
images of a 7 x 14 starter array under all 6 permutations of the symbols.
A triple of columns then shows all 27 tuples exactly when the 7 starter rows
show, on it, each of the four non-constant patterns aab, aba, baa and abc.

The starter is two 7 x 7 circulant blocks, given by words p and q of length 7:
row i has p[(j - i) % 7] in column j and q[(j - i) % 7] in column 7 + j.
That leaves 3^14 pairs (p, q). First all p good on their own are kept, then
every pair of kept words is tried; each pair is seen, so the counts are exact.

The first array found is written at once to the certificate file. The state
file holds the next index of p to try and the number of pairs found so far.
Standard library only; one process; no randomness.
"""

import itertools
import os
import sys
import time

M = 7
K = 2 * M
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE)
STATE = os.path.join(WORK, "state", "starter.txt")
CERT = os.path.join(WORK, "results", "CA-t3-k14-v3.txt")


def pattern_bit(x, y, z):
    if x == y:
        return 0 if y == z else 1
    if x == z:
        return 2
    return 4 if y == z else 8


BITS = [[[pattern_bit(x, y, z) for z in range(3)] for y in range(3)] for x in range(3)]


def orbits():
    """One representative of each class of column triples under the 7-cycle."""
    seen, reps = set(), []
    for triple in itertools.combinations(range(K), 3):
        if triple in seen:
            continue
        reps.append(triple)
        for s in range(M):
            seen.add(tuple(sorted(c // M * M + (c + s) % M for c in triple)))
    return reps


def covers(starter_words, reps):
    """starter_words is p + q; a triple's 7 rows are its 7 cyclic shifts."""
    for a, b, c in reps:
        got = 0
        for i in range(M):
            got |= BITS[starter_words[a // M * M + (a - i) % M]][
                starter_words[b // M * M + (b - i) % M]
            ][starter_words[c // M * M + (c - i) % M]]
        if got != 15:
            return False
    return True


def expand(w):
    rows = [(s,) * K for s in range(3)]
    for i in range(M):
        base = [w[j // M * M + (j - i) % M] for j in range(K)]
        rows += [tuple(g[x] for x in base) for g in itertools.permutations(range(3))]
    return rows


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", newline="\n") as f:
        f.write(text)
    os.replace(path + ".tmp", path)


def main():
    begun = time.time()
    start = found = 0
    if "--fresh" not in sys.argv[1:] and os.path.exists(STATE):
        with open(STATE) as f:
            state = dict(line.split() for line in f)
        start, found = int(state["next"]), int(state["found"])
    reps = orbits()
    inside = [t for t in reps if t[2] < M]
    words = [p for p in itertools.product(range(3), repeat=M) if covers(p, inside)]
    mixed = [t for t in reps if t[0] < M <= t[2]]
    print(f"{len(reps)} classes of column triples, {len(inside)} inside one block")
    print(f"{len(words)} of {3 ** M} words are good alone; starting at word {start}")
    for n in range(start, len(words)):
        for q in words:
            if covers(words[n] + q, mixed):
                found += 1
                if found == 1:
                    write(CERT, "problem: covering-arrays\nstrength: 3\nfactors: 14\n"
                          "symbols: 3\nrows: 45\n\n" + "".join(
                              " ".join(map(str, r)) + "\n" for r in expand(words[n] + q)))
                    print(f"first pair: p={words[n]} q={q}, {time.time() - begun:.1f} s")
        write(STATE, f"next {n + 1}\nfound {found}\n")
    print(f"done: {found} pairs of {len(words) ** 2}, {time.time() - begun:.1f} s")


if __name__ == "__main__":
    main()
