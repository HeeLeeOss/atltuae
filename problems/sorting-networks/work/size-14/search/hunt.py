"""Search for small sorting networks on 14 channels (Python standard library only).

Method, in the spirit of SorterHunter (re-implemented from its general description, no code or
network copied):

1. A fixed prefix (default: the 4-layer hypercube on 16 channels with the two end channels
   removed, 24 comparators; or none).
2. The distinct unsorted 0-1 vectors left by the prefix are kept bit-sliced: wire c is an
   integer whose bit k is bit c of vector k.
3. A completion adds comparators chosen at random among the useful ones (some vector has 1 on
   the lower channel and 0 on the higher), optionally with the mirror comparator as well, until
   at most --exact distinct unsorted vectors remain; an exact depth-first search then finishes
   with the fewest comparators it can find within the size budget.
4. Local search: keep the best network; repeatedly keep a random-length start of it (beyond the
   fixed prefix), perhaps drop or change one comparator there, and complete again. Equal sizes
   are accepted, so the walk drifts on plateaus.

Every network kept is re-checked here on all 2^14 inputs. The only judge is check.py.

Usage, from the repository root:
  python -I -B problems/sorting-networks/work/size-14/search/hunt.py [--minutes M] [--workers W]
      [--prefix green|none] [--symmetric 0|1] [--exact K] [--seed S]

It reads and updates state/hunt.json, and writes results/size-14.txt only when it holds a
network smaller than the one already there.
"""

import argparse
import json
import multiprocessing
import os
import random
import sys
import time

N = 14
HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
STATE = os.path.join(FOLDER, "state", "hunt.json")
OUT = os.path.join(FOLDER, "results", "size-14.txt")
PAIRS = [(i, j) for i in range(N) for j in range(i + 1, N)]


def green_prefix():
    """Hypercube layers on 16 channels, channels 0 and 15 removed, renumbered 0..13."""
    comps = []
    for b in (1, 2, 4, 8):
        for x in range(16):
            if not x & b:
                y = x | b
                if 1 <= x <= 14 and 1 <= y <= 14:
                    comps.append((x - 1, y - 1))
    return comps


def apply_explicit(vectors, comps):
    out = set()
    for v in vectors:
        for i, j in comps:
            if (v >> i) & 1 and not (v >> j) & 1:
                v ^= (1 << i) | (1 << j)
        out.add(v)
    return out


def is_sorted(v):
    # sorted means zeros on low channels, ones on high channels: v == ones << (N - w)
    w = bin(v).count("1")
    return v == ((1 << w) - 1) << (N - w)


def unsorted_after(comps):
    return sorted(v for v in apply_explicit(range(1 << N), comps) if not is_sorted(v))


def sorts(comps):
    wires = []
    total = 1 << N
    for i in range(N):
        half = 1 << i
        value = ((1 << half) - 1) << half
        period = half << 1
        while period < total:
            value |= value << period
            period <<= 1
        wires.append(value)
    for i, j in comps:
        a, b = wires[i], wires[j]
        wires[i], wires[j] = a & b, a | b
    return all(not (wires[i] & ~wires[i + 1]) for i in range(N - 1))


def depth(comps):
    layer = [0] * N
    for i, j in comps:
        layer[i] = layer[j] = max(layer[i], layer[j]) + 1
    return max(layer)


def slice_vectors(vectors):
    wires = [0] * N
    for k, v in enumerate(vectors):
        for c in range(N):
            if (v >> c) & 1:
                wires[c] |= 1 << k
    return wires


def extract(wires):
    mask = 0
    for c in range(N - 1):
        mask |= wires[c] & ~wires[c + 1]
    out = set()
    while mask:
        low = mask & -mask
        k = low.bit_length() - 1
        mask ^= low
        v = 0
        for c in range(N):
            if (wires[c] >> k) & 1:
                v |= 1 << c
        out.add(v)
    return out


def lower_bound(vectors):
    worst = 0
    touched = 0
    for v in vectors:
        w = bin(v).count("1")
        target = ((1 << w) - 1) << (N - w)
        worst = max(worst, bin(v & ~target).count("1"))
        touched |= v ^ target
    return max(worst, (bin(touched).count("1") + 1) // 2)


def step(vectors, i, j):
    mi, mj = 1 << i, 1 << j
    out = set()
    for v in vectors:
        if v & mi and not v & mj:
            v ^= mi | mj
        if not is_sorted(v):
            out.add(v)
    return frozenset(out)


class Exact:
    """Fewest comparators sorting a small set of vectors, by depth-first search with memo."""

    def __init__(self, node_limit):
        self.failed = {}
        self.node_limit = node_limit
        self.nodes = 0

    def solve(self, vectors, budget):
        vectors = frozenset(vectors)
        for d in range(lower_bound(vectors), budget + 1):
            self.nodes = 0
            found = self.dfs(vectors, d, None)
            if found is not None:
                return found
            if self.nodes > self.node_limit:
                return None
        return None

    def dfs(self, vectors, d, last):
        if not vectors:
            return []
        if d == 0 or lower_bound(vectors) > d:
            return None
        if self.failed.get(vectors, -1) >= d:
            return None
        self.nodes += 1
        if self.nodes > self.node_limit:
            return None
        for i, j in PAIRS:
            if last is not None and i not in last and j not in last and (i, j) < last:
                continue  # disjoint comparators commute: try one order only
            mi, mj = 1 << i, 1 << j
            if not any(v & mi and not v & mj for v in vectors):
                continue
            rest = self.dfs(step(vectors, i, j), d - 1, (i, j))
            if rest is not None:
                return [(i, j)] + rest
            if self.nodes > self.node_limit:
                return None
        self.failed[vectors] = max(self.failed.get(vectors, -1), d)
        return None


def complete(start, base_vectors, rng, symmetric, exact_at, budget, node_limit):
    """Extend `start` (already applied to give base_vectors) to a sorting network, or None."""
    wires = slice_vectors(base_vectors)
    for i, j in start:
        a, b = wires[i], wires[j]
        wires[i], wires[j] = a & b, a | b
    comps = list(start)
    while True:
        if len(comps) >= budget:
            return None
        useful = [(i, j) for i, j in PAIRS if wires[i] & ~wires[j]]
        if not useful:
            return comps
        left = extract(wires)
        if len(left) <= exact_at:
            room = budget - len(comps)
            if lower_bound(left) > room:
                return None
            tail = Exact(node_limit).solve(left, room)
            if tail is None:
                return None
            return comps + tail
        i, j = rng.choice(useful)
        moves = [(i, j)]
        if symmetric:
            mirror = (N - 1 - j, N - 1 - i)
            if mirror != (i, j):
                moves.append(mirror)
        for a_, b_ in moves:
            a, b = wires[a_], wires[b_]
            if a & ~b:
                wires[a_], wires[b_] = a & b, a | b
                comps.append((a_, b_))


def worker(args):
    seed, seconds, prefix_name, symmetric, exact_at, start_best, node_limit = args
    rng = random.Random(seed)
    prefix = green_prefix() if prefix_name == "green" else []
    base = unsorted_after(prefix)
    best = None
    if start_best and start_best[: len(prefix)] == prefix and sorts(start_best):
        best = list(start_best)
    tries = 0
    sizes = {}
    deadline = time.time() + seconds
    while time.time() < deadline:
        tries += 1
        if best is None or rng.random() < 0.05:
            start = []
            budget = (len(best) - len(prefix)) if best else 80
        else:
            body = best[len(prefix):]
            k = rng.randrange(0, len(body))
            start = body[:k]
            r = rng.random()
            if start and r < 0.4:
                del start[rng.randrange(len(start))]
            elif start and r < 0.7:
                start[rng.randrange(len(start))] = rng.choice(PAIRS)
            budget = len(body)
        net = complete(start, base, rng, symmetric, exact_at, budget, node_limit)
        if net is None:
            continue
        full = prefix + net
        sizes[len(full)] = sizes.get(len(full), 0) + 1
        if best is None or len(full) <= len(best):
            if sorts(full):
                best = full
    return {"seed": seed, "tries": tries, "best": best, "sizes": sizes}


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as handle:
            return json.load(handle)
    return {"next_seed": 0, "best": None, "runs": []}


def save_state(state):
    tmp = STATE + ".tmp"
    with open(tmp, "w") as handle:
        json.dump(state, handle, indent=1)
    os.replace(tmp, STATE)


def current_size():
    if not os.path.exists(OUT):
        return None
    with open(OUT) as handle:
        for line in handle:
            if line.startswith("size:"):
                return int(line.split(":")[1])
    return None


def write_result(comps):
    lines = ["problem: sorting-networks", "channels: %d" % N, "size: %d" % len(comps),
             "depth: %d" % depth(comps), ""]
    for k in range(0, len(comps), 10):
        lines.append(" ".join("%d,%d" % c for c in comps[k:k + 10]))
    tmp = OUT + ".tmp"
    with open(tmp, "w", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    os.replace(tmp, OUT)


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=5.0)
    p.add_argument("--workers", type=int, default=24)
    p.add_argument("--rounds", type=int, default=1, help="rounds of --minutes; state saved after each")
    p.add_argument("--prefix", choices=["green", "none"], default="green")
    p.add_argument("--symmetric", type=int, default=1)
    p.add_argument("--exact", type=int, default=12)
    p.add_argument("--nodes", type=int, default=20000)
    p.add_argument("--fresh", action="store_true", help="ignore the stored best network as a start")
    a = p.parse_args(argv)
    state = load_state()
    for _ in range(a.rounds):
        start_best = None if a.fresh else state["best"]
        seeds = list(range(state["next_seed"], state["next_seed"] + a.workers))
        jobs = [(s, a.minutes * 60, a.prefix, bool(a.symmetric), a.exact, start_best, a.nodes)
                for s in seeds]
        t0 = time.time()
        with multiprocessing.Pool(a.workers) as pool:
            outs = pool.map(worker, jobs)
        sizes = {}
        tries = 0
        round_best = None
        for o in outs:
            tries += o["tries"]
            for k, v in o["sizes"].items():
                sizes[k] = sizes.get(k, 0) + v
            if o["best"] and (round_best is None or len(o["best"]) < len(round_best)):
                round_best = o["best"]
        state["next_seed"] = seeds[-1] + 1
        if round_best and (state["best"] is None or len(round_best) < len(state["best"])):
            state["best"] = round_best
        run = {"seeds": [seeds[0], seeds[-1]], "seconds": round(time.time() - t0, 1),
               "options": {"prefix": a.prefix, "symmetric": a.symmetric, "exact": a.exact,
                           "nodes": a.nodes, "fresh": a.fresh},
               "tries": tries, "round_best": len(round_best) if round_best else None,
               "sizes": {str(k): sizes[k] for k in sorted(sizes)[:6]}}
        state["runs"].append(run)
        save_state(state)
        print(json.dumps(run), flush=True)
        best = state["best"]
        if best and sorts(best):
            have = current_size()
            if have is None or len(best) < have:
                write_result(best)
                print("wrote results file: size %d depth %d" % (len(best), depth(best)), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
