"""Repair search: a 22-row array, less one row, annealed from a low temperature.

Usage: python -I -B problems/covering-arrays/work/CA-t2-k9-v4/search/repair.py
           [--seeds N] [--first N] [--steps S] [--workers W] [--hot T]

Each seed makes a CA(22; 2, 9, 4) with the symmetry that swaps two symbols in every column, removes the
row whose loss leaves the fewest pairs uncovered, and anneals the 21 rows without any symmetry. It
prints the costs before and after. Only an array of cost 0 is written, as the certificate.
"""

import argparse
import multiprocessing
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anneal

SPEC = ",".join(["1s"] * 9)


def work(job):
    seed, steps, hot = job
    _, cost, table, _ = anneal.anneal((seed, 22, 9, SPEC, "2x9,1x4", 400_000, 0.7, 0.12))
    if cost:
        return None
    start = min((table[:r] + table[r + 1:] for r in range(22)), key=anneal.missing)
    plain = ",".join(["1i"] * 9)
    _, cost, best, _ = anneal.anneal((seed, 21, 9, plain, "1x21", steps, hot, 0.12), start)
    return anneal.missing(start), cost, best


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=96)
    parser.add_argument("--first", type=int, default=0)
    parser.add_argument("--steps", type=int, default=2_000_000)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--hot", type=float, default=0.3)
    args = parser.parse_args()
    before, after = {}, {}
    with multiprocessing.Pool(args.workers) as pool:
        for out in pool.imap_unordered(work, [(s, args.steps, args.hot) for s in range(args.first, args.first + args.seeds)]):
            if out:
                before[out[0]] = before.get(out[0], 0) + 1
                after[out[1]] = after.get(out[1], 0) + 1
                if out[1] == 0:
                    anneal.certify(out[2])
    print("cost after removing a row:", sorted(before.items()))
    print("cost after annealing:", sorted(after.items()))


if __name__ == "__main__":
    main()
