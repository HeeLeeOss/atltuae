"""Beam search for small sorting networks on 14 channels (Python standard library only).

A fixed prefix is applied to all 2^14 0-1 inputs, and the distinct unsorted vectors left are
the starting state. A state is a set of distinct unsorted vectors. States are kept in buckets by
the number of comparators used so far. Each bucket is cut to the --beam states with the fewest
vectors (ties broken at random by the job's seed), and each kept state is extended by every
useful comparator (with --symmetric 1, by the comparator followed by its mirror image
(i, j) -> (13-j, 13-i) when that is still useful). States with at most --exact vectors are also
handed to an exact depth-first search that looks for a completion shorter than the best found.

Every network kept is re-checked on all 2^14 inputs here. The only judge is check.py.

Usage, from the repository root:
  python -I -B problems/sorting-networks/work/size-14/search/beam.py --jobs JOBS [--workers W]

JOBS is a comma-separated list of PREFIX:BEAM:SYMMETRIC:SEED, for example green4:400:1:0.
Prefixes: green4, green3, green2 (the first 4, 3 or 2 hypercube layers on 16 channels with the
two end channels removed), cubeX-Y (all 4 hypercube layers with channels X and Y removed;
cube0-15 is green4), mirror1 (the layer (i, 13-i)), none.

State: state/beam.json (every job run, its result size and time; the best network).
Writes results/size-14.txt only when its network is smaller than the one already there.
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
STATE = os.path.join(FOLDER, "state", "beam.json")
OUT = os.path.join(FOLDER, "results", "size-14.txt")
PAIRS = [(i, j) for i in range(N) for j in range(i + 1, N)]


def prefix(name):
    if name.startswith("green"):
        layers = int(name[5:])
        comps = []
        for b in (1, 2, 4, 8)[:layers]:
            for x in range(16):
                if not x & b:
                    y = x | b
                    if 1 <= x <= 14 and 1 <= y <= 14:
                        comps.append((x - 1, y - 1))
        return comps
    if name.startswith("cube"):
        # cubeX-Y: the 4 hypercube layers on 16 channels with channels X and Y removed
        x, y = (int(t) for t in name[4:].split("-"))
        keep = [c for c in range(16) if c not in (x, y)]
        index = {c: k for k, c in enumerate(keep)}
        comps = []
        for b in (1, 2, 4, 8):
            for u in range(16):
                if not u & b and u in index and (u | b) in index:
                    comps.append((index[u], index[u | b]))
        return comps
    if name == "mirror1":
        return [(i, N - 1 - i) for i in range(N // 2)]
    if name == "none":
        return []
    raise ValueError(name)


def is_sorted(v):
    w = bin(v).count("1")
    return v == ((1 << w) - 1) << (N - w)


def step(vectors, i, j):
    mi, mj = 1 << i, 1 << j
    out = set()
    for v in vectors:
        if v & mi and not v & mj:
            v ^= mi | mj
            if is_sorted(v):
                continue
        out.add(v)
    return frozenset(out)


def useful(vectors, i, j):
    mi, mj = 1 << i, 1 << j
    for v in vectors:
        if v & mi and not v & mj:
            return True
    return False


def start_state(comps):
    out = set()
    for v in range(1 << N):
        for i, j in comps:
            if (v >> i) & 1 and not (v >> j) & 1:
                v ^= (1 << i) | (1 << j)
        if not is_sorted(v):
            out.add(v)
    return frozenset(out)


def sorts(comps):
    return not start_state(comps)


def depth(comps):
    layer = [0] * N
    for i, j in comps:
        layer[i] = layer[j] = max(layer[i], layer[j]) + 1
    return max(layer) if comps else 0


def lower_bound(vectors):
    worst = 0
    touched = 0
    for v in vectors:
        w = bin(v).count("1")
        target = ((1 << w) - 1) << (N - w)
        worst = max(worst, bin(v & ~target).count("1"))
        touched |= v ^ target
    return max(worst, (bin(touched).count("1") + 1) // 2)


class Exact:
    def __init__(self, node_limit):
        self.failed = {}
        self.node_limit = node_limit
        self.nodes = 0

    def solve(self, vectors, budget):
        self.nodes = 0
        for d in range(lower_bound(vectors), budget + 1):
            found = self.dfs(vectors, d, None)
            if found is not None:
                return found
            if self.nodes > self.node_limit:
                return None
        return None

    def dfs(self, vectors, d, last):
        if not vectors:
            return []
        if d == 0 or lower_bound(vectors) > d or self.failed.get(vectors, -1) >= d:
            return None
        self.nodes += 1
        if self.nodes > self.node_limit:
            return None
        for i, j in PAIRS:
            if last is not None and i not in last and j not in last and (i, j) < last:
                continue  # disjoint comparators commute: one order only
            if not useful(vectors, i, j):
                continue
            rest = self.dfs(step(vectors, i, j), d - 1, (i, j))
            if rest is not None:
                return [(i, j)] + rest
            if self.nodes > self.node_limit:
                return None
        self.failed[vectors] = max(self.failed.get(vectors, -1), d)
        return None


def moves(vectors, symmetric):
    for i, j in PAIRS:
        if not useful(vectors, i, j):
            continue
        after = step(vectors, i, j)
        comps = [(i, j)]
        if symmetric:
            a, b = N - 1 - j, N - 1 - i
            if (a, b) != (i, j) and useful(after, a, b):
                after = step(after, a, b)
                comps.append((a, b))
        yield comps, after


def run_job(job):
    name, beam, symmetric, seed, exact_at, nodes, limit = job
    rng = random.Random(seed)
    pre = prefix(name)
    t0 = time.time()
    buckets = {len(pre): {start_state(pre): []}}
    best = None
    exact = Exact(nodes)
    count = len(pre)
    while count <= limit and (best is None or count < len(best)):
        current = buckets.pop(count, {})
        if not current:
            count += 1
            continue
        keys = sorted(current, key=lambda s: (len(s), rng.random()))[:beam]
        for state in keys:
            comps = current[state]
            if not state:
                if best is None or len(pre) + len(comps) < len(best):
                    best = pre + comps
                continue
            if exact_at and len(state) <= exact_at:
                room = (len(best) - 1 if best else limit) - count
                if room > 0 and lower_bound(state) <= room:
                    tail = exact.solve(state, room)
                    if tail is not None:
                        net = pre + comps + tail
                        if best is None or len(net) < len(best):
                            best = net
            for mv, after in moves(state, symmetric):
                k = count + len(mv)
                bucket = buckets.setdefault(k, {})
                if after not in bucket:
                    bucket[after] = comps + mv
        # Memory: a bucket only ever keeps `beam` states when its turn comes, so trimming
        # future buckets to 2 x beam loses little. (A first version kept up to 40 x beam
        # and, with beams of 3,000 to 10,000 on 23 workers, ran the machine out of memory.)
        for k in list(buckets):
            if len(buckets[k]) > beam * 4:
                kept = sorted(buckets[k], key=lambda s: (len(s), rng.random()))[: beam * 2]
                buckets[k] = {s: buckets[k][s] for s in kept}
        if len(exact.failed) > 200000:
            exact.failed.clear()
        count += 1
    if best is not None and not sorts(best):
        best = None
    return {"job": "%s:%d:%d:%d" % (name, beam, symmetric, seed), "exact": exact_at,
            "size": len(best) if best else None, "seconds": round(time.time() - t0, 1),
            "best": best}


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as handle:
            return json.load(handle)
    return {"best": None, "runs": []}


def save_state(state):
    tmp = STATE + ".tmp"
    with open(tmp, "w") as handle:
        json.dump(state, handle, indent=0)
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
    p.add_argument("--jobs", required=True)
    p.add_argument("--workers", type=int, default=24)
    p.add_argument("--exact", type=int, default=0, help="exact finish for states with <= K vectors")
    p.add_argument("--nodes", type=int, default=5000, help="node limit of each exact search")
    p.add_argument("--limit", type=int, default=60)
    a = p.parse_args(argv)
    jobs = []
    for spec in a.jobs.split(","):
        name, beam, sym, seed = spec.split(":")
        jobs.append((name, int(beam), int(sym), int(seed), a.exact, a.nodes, a.limit))
    state = load_state()
    with multiprocessing.Pool(min(a.workers, len(jobs))) as pool:
        for out in pool.imap_unordered(run_job, jobs):
            best = out.pop("best")
            state["runs"].append(out)
            if best and (state["best"] is None or len(best) < len(state["best"])):
                state["best"] = best
            save_state(state)
            print(json.dumps(out), flush=True)
            if state["best"]:
                have = current_size()
                if have is None or len(state["best"]) < have:
                    write_result(state["best"])
                    print("wrote results file: size %d" % len(state["best"]), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
