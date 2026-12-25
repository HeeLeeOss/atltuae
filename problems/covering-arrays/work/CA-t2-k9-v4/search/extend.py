"""Exact column extension of 21-row covering arrays with 4 symbols.

Usage (from the repository root):
    python -I -B problems/covering-arrays/work/CA-t2-k9-v4/search/extend.py
        [--base K] [--steps S] [--minutes M] [--workers W] [--rows N]
        [--columns SPEC] [--cycles SPEC]

Each seed: anneal.py makes a CA(rows; 2, K, 4) from a random start, with the symmetry of
--columns and --cycles (as in anneal.py) if given. Then every column that can be
added to it is found by backtracking (up to renaming the new column's symbols), and the largest set
of such columns that are also compatible with each other is found by a complete clique search. So for
each base array the largest number of columns reachable by adding columns is exact, not sampled; the
base arrays themselves are only a random sample. An array of 9 columns is written as the certificate.

After each batch state/extend-<settings>.txt is replaced: next seed, seconds, bases made, distinct
classes seen (counted by an invariant, so at least that many inequivalent arrays), bases by columns
reached, and one array with the most columns. The same command goes on from there.
"""

import argparse
import hashlib
import itertools
import multiprocessing
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anneal

SYMS = 4


def extensions(table):
    """All columns that can be added, each once, with symbols named in order of first row."""
    rows, cols = len(table), len(table[0])
    # Group c * 4 + a: the rows with symbol a in column c. Each group must see all four new symbols.
    groups = [[c * SYMS + row[c] for c in range(cols)] for row in table]
    left = [0] * (cols * SYMS)
    for row in groups:
        for g in row:
            left[g] += 1
    seen = [0] * (cols * SYMS)
    bits = [bin(m).count("1") for m in range(16)]
    colour = [-1] * rows
    out = []

    def allowed(r, used):
        """Symbols row r can take so that no group is left with too few rows."""
        mask = 0
        for a in range(min(used + 1, SYMS)):
            for g in groups[r]:
                if left[g] - 1 < SYMS - bits[seen[g] | 1 << a]:
                    break
            else:
                mask |= 1 << a
        return mask

    def extend(used, todo):
        if not todo:
            names = {}
            out.append(tuple(names.setdefault(a, len(names)) for a in colour))
            return
        # Branch on the row with fewest choices; a row with none ends the branch.
        pick, least = -1, 9
        for r in todo:
            mask = allowed(r, used)
            if bits[mask] < least:
                pick, least, best = r, bits[mask], mask
                if least < 2:
                    break
        if least == 0:
            return
        rest = [r for r in todo if r != pick]
        for a in range(SYMS):
            if best >> a & 1:
                colour[pick] = a
                saved = [seen[g] for g in groups[pick]]
                for g in groups[pick]:
                    left[g] -= 1
                    seen[g] |= 1 << a
                extend(max(used, a + 1), rest)
                for g, old in zip(groups[pick], saved):
                    left[g] += 1
                    seen[g] = old
        colour[pick] = -1

    extend(0, list(range(rows)))
    return out


def largest(columns):
    """A largest set of pairwise compatible columns (complete search)."""
    ok = [
        {j for j in range(len(columns)) if j > i and len(set(zip(columns[i], columns[j]))) == SYMS * SYMS}
        for i in range(len(columns))
    ]
    best = []

    def grow(chosen, room):
        nonlocal best
        if len(chosen) > len(best):
            best = chosen
        for i in sorted(room):
            if len(chosen) + len(room) <= len(best):
                return
            room = room - {i}
            grow(chosen + [i], room & ok[i])

    grow([], set(range(len(columns))))
    return [columns[i] for i in best]


def invariant(table):
    """Equal for arrays that differ only by reordering rows and columns and renaming symbols."""
    near = [sorted(sum(a == b for a, b in zip(r, s)) for s in table) for r in table]
    freq = sorted(sorted(sum(row[c] == a for row in table) for a in range(SYMS)) for c in range(len(table[0])))
    return str((sorted(near), freq))


def work(job):
    """(made a base?, its class, number of extension columns, the widest array)."""
    seed, rows, base, steps, columns, cycles = job
    _, cost, table, _ = anneal.anneal((seed, rows, base, columns, cycles, steps, 0.7, 0.12))
    if cost:
        return None
    columns = extensions(table)
    added = largest(columns)
    wide = [row + [column[r] for column in added] for r, row in enumerate(table)]
    if anneal.missing(wide):
        raise AssertionError("an extended array is not covering")
    return invariant(table), len(columns), wide


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=21)
    parser.add_argument("--base", type=int, default=6)
    parser.add_argument("--steps", type=int, default=300_000)
    parser.add_argument("--minutes", type=float, default=1.0)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--columns")
    parser.add_argument("--cycles")
    args = parser.parse_args()
    columns = args.columns or ",".join(["1i"] * args.base)
    cycles = args.cycles or "1x%d" % args.rows
    settings = "rows=%d base=%d steps=%d columns=%s cycles=%s" % (args.rows, args.base, args.steps, columns, cycles)
    label = "-%s-%s" % (columns.replace(",", "_"), cycles.replace(",", "_")) if args.columns else ""
    path = os.path.join(anneal.STATE, "extend-%dx%d%s-%d.txt" % (args.rows, args.base, label, args.steps))
    first, spent, made, most, reach, widest, classes = 0, 0.0, 0, 0, {}, [], set()
    try:
        with open(path, encoding="ascii") as handle:
            head, body, tail = handle.read().split("\n\n")
        fields = dict(line.split(": ", 1) for line in head.split("\n"))
        first, spent, made = int(fields["next seed"]), float(fields["seconds"]), int(fields["bases"])
        most = int(fields["most extension columns"])
        reach = dict(map(int, item.split("x")) for item in fields["columns reached x bases"].split())
        widest = [[int(cell) for cell in line.split()] for line in body.split("\n")]
        classes = set(tail.split())
    except FileNotFoundError:
        pass
    begin = time.monotonic()
    with multiprocessing.Pool(args.workers) as pool:
        while time.monotonic() - begin < args.minutes * 60:
            batch = range(first, first + args.workers * 8)
            for out in pool.imap_unordered(work, [(s, args.rows, args.base, args.steps, columns, cycles) for s in batch]):
                if out is None:
                    continue
                made += 1
                classes.add(hashlib.sha256(out[0].encode()).hexdigest()[:12])
                most = max(most, out[1])
                wide = out[2]
                reach[len(wide[0])] = reach.get(len(wide[0]), 0) + 1
                if not widest or len(wide[0]) > len(widest[0]):
                    widest = wide
                if len(wide[0]) >= 9:
                    anneal.certify([row[:9] for row in wide])
            first = batch.stop
            text = (
                "settings: %s\nnext seed: %d\nseconds: %.1f\nbases: %d\nclasses: %d\n"
                "most extension columns: %d\ncolumns reached x bases: %s"
                % (settings, first, spent + time.monotonic() - begin, made, len(classes), most,
                   " ".join("%dx%d" % item for item in sorted(reach.items())))
            )
            if widest:
                anneal.replace(path, text + "\n\n" + anneal.rows_text(widest) + "\n" + "\n".join(sorted(classes)) + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
