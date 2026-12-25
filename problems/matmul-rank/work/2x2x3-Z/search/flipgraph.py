"""Flip-graph random walk for integer matrix multiplication schemes (standard library only).

Starts from the naive n*m*p-product scheme for <n,m,p> and walks the flip graph
(Kauers and Moosbauer, "Flip graphs for matrix multiplication", 2022), method
re-implemented here from its description; no scheme from any source is used.

A scheme is a list of rank-one terms (u, v, w) with integer entries. Moves:
  flip:      two terms share a factor a (up to sign) in the same slot:
             a(x)b1(x)c1 + a(x)b2(x)c2 = a(x)(b1+s*b2)(x)c1 + a(x)b2(x)(c2-s*c1)
  reduction: two terms share two factors (up to sign): merge them into one term;
             a term with a zero factor is dropped.
  plus:      when stuck on a plateau for a long time, split one term into two
             (rank +1) to escape.
Coefficients are capped (--cap) so the scheme stays small.

Every scheme written is re-checked here by full tensor expansion before saving.

Usage (from the repository root):
  python -I -B problems/matmul-rank/work/2x2x3-Z/search/flipgraph.py [--seed S] [--steps N]
      [--target R] [--cap C] [--plateau L]
Checkpoint: problems/matmul-rank/work/2x2x3-Z/state/checkpoint.json (best scheme, next seed).
Output when the target is reached: problems/matmul-rank/work/2x2x3-Z/results/2x2x3-Z.txt
"""

import argparse
import json
import os
import random
import time

N, M, P = 2, 2, 3
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE)
STATE = os.path.join(WORK, "state", "checkpoint.json")
OUT = os.path.join(WORK, "results", "2x2x3-Z.txt")


def naive():
    terms = []
    for i in range(N):
        for k in range(M):
            for j in range(P):
                u = [0] * (N * M); u[i * M + k] = 1
                v = [0] * (M * P); v[k * P + j] = 1
                w = [0] * (N * P); w[i * P + j] = 1
                terms.append((tuple(u), tuple(v), tuple(w)))
    return terms


def verify(terms):
    total = {}
    for u, v, w in terms:
        for x, a in enumerate(u):
            if a:
                for y, b in enumerate(v):
                    if b:
                        for z, c in enumerate(w):
                            if c:
                                total[(x, y, z)] = total.get((x, y, z), 0) + a * b * c
    for a in range(N):
        for b in range(M):
            for d in range(P):
                if total.pop((a * M + b, b * P + d, a * P + d), 0) != 1:
                    return False
    return all(val == 0 for val in total.values())


def neg(t):
    return tuple(-x for x in t)


def canon(vec):
    """(sign, canonical vector): first non-zero entry made positive."""
    for x in vec:
        if x:
            return (1, vec) if x > 0 else (-1, neg(vec))
    return (0, vec)


def add(a, b, s=1):
    return tuple(x + s * y for x, y in zip(a, b))


def zero(t):
    return not any(t)


def normalize(terms):
    """Drop zero terms; make u and v canonical (sign pushed into w)."""
    out = []
    for u, v, w in terms:
        if zero(u) or zero(v) or zero(w):
            continue
        su, u = canon(u)
        sv, v = canon(v)
        if su * sv < 0:
            w = neg(w)
        out.append((u, v, w))
    return out


def reduce_once(terms):
    """Merge one pair sharing two factors up to sign; return new list or None."""
    n = len(terms)
    for slot_keep in range(3):
        seen = {}
        for idx, t in enumerate(terms):
            o1, o2 = [t[s] for s in range(3) if s != slot_keep]
            s1, c1 = canon(o1)
            s2, c2 = canon(o2)
            key = (c1, c2)
            if key in seen:
                j, sj = seen[key]
                # t = (s1 s2) c1 (x) c2 (x) x_t ; terms[j] = sj c1 (x) c2 (x) x_j
                tj = terms[j]
                merged_x = add(tuple(s1 * s2 * x for x in t[slot_keep]),
                               tuple(sj * x for x in tj[slot_keep]))
                parts = []
                it = iter([c1, c2])
                for s in range(3):
                    parts.append(merged_x if s == slot_keep else next(it))
                rest = [terms[k] for k in range(n) if k not in (idx, j)]
                rest.append(tuple(parts))
                return normalize(rest)
            seen[key] = (idx, s1 * s2)
    return None


def reduce_all(terms):
    while True:
        r = reduce_once(terms)
        if r is None:
            return terms
        terms = r


def flip_candidates(terms):
    """Pairs (i, j, slot, sign) where terms i and j share factor in slot up to sign."""
    groups = {}
    for idx, t in enumerate(terms):
        for slot in range(3):
            s, c = canon(t[slot])
            groups.setdefault((slot, c), []).append((idx, s))
    pairs = []
    for (slot, _), members in groups.items():
        if len(members) > 1:
            for a in range(len(members)):
                for b in range(len(members)):
                    if a != b:
                        (i, si), (j, sj) = members[a], members[b]
                        pairs.append((i, j, slot, si * sj))
    return pairs


def flip(terms, i, j, slot, rel, rng, cap):
    """terms[i] slot = rel * terms[j] slot. Rewrite with a random choice of the other two slots."""
    others = [s for s in range(3) if s != slot]
    if rng.random() < 0.5:
        others.reverse()
    b, c = others
    ti, tj = list(terms[i]), list(terms[j])
    # ti = (rel a_j) (x) bi (x) ci = a_j (x) (rel bi) (x) ci, so both terms share a_j exactly.
    bi = tuple(rel * x for x in ti[b])
    ci = ti[c]
    s = rng.choice((1, -1))
    new_bi = add(bi, tj[b], s)            # a_j (x) (bi + s bj) (x) ci
    new_cj = add(tj[c], ci, -s)           # a_j (x) bj (x) (cj - s ci)
    if max(map(abs, new_bi + new_cj), default=0) > cap:
        return None
    ni = [None] * 3; nj = [None] * 3
    ni[slot] = tj[slot]; ni[b] = new_bi; ni[c] = ci
    nj[slot] = tj[slot]; nj[b] = tj[b]; nj[c] = new_cj
    out = list(terms)
    out[i] = tuple(ni); out[j] = tuple(nj)
    return normalize(out)


def plus(terms, rng, cap):
    """Rank +1: split a term, (u,v,w) = (u, v - v', w) + (u, v', w), with v' taken from a random
    term so the two parts can later flip with it."""
    k = rng.randrange(len(terms))
    u, v, w = terms[k]
    other = terms[rng.randrange(len(terms))][1]
    v2 = add(v, other, -1)
    if zero(v2) or max(map(abs, v2)) > cap:
        return None
    out = list(terms)
    out[k] = (u, v2, w)
    out.append((u, other, w))
    return normalize(out)


def write_scheme(terms, path):
    lines = ["problem: matmul-rank", "field: Z", "n: %d" % N, "m: %d" % M, "p: %d" % P,
             "rank: %d" % len(terms), ""]
    for u, v, w in terms:
        lines.append("%s | %s | %s" % (" ".join(map(str, u)), " ".join(map(str, v)),
                                       " ".join(map(str, w))))
    tmp = path + ".tmp"
    with open(tmp, "w", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    os.replace(tmp, path)


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as fh:
            return json.load(fh)
    return {"next_seed": 0, "best_rank": None, "best": None, "log": []}


def save_state(state):
    tmp = STATE + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(state, fh, indent=1)
    os.replace(tmp, STATE)


def run(seed, steps, target, cap, plateau):
    rng = random.Random(seed)
    terms = normalize(naive())
    assert verify(terms)
    best = list(terms)
    since = 0
    for step in range(steps):
        cand = flip_candidates(terms)
        new = None
        if cand and since < plateau:
            i, j, slot, rel = rng.choice(cand)
            new = flip(terms, i, j, slot, rel, rng, cap)
        elif since >= plateau:
            new = plus(terms, rng, cap)
            since = 0
        if new is None:
            since += 1
            continue
        new = reduce_all(new)
        terms = new
        since += 1
        if len(terms) < len(best):
            if not verify(terms):
                raise RuntimeError("internal error: invalid scheme at step %d" % step)
            best = list(terms)
            since = 0
            if len(best) <= target:
                return best, step + 1
    return best, steps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=None, help="default: next seed in checkpoint")
    ap.add_argument("--seeds", type=int, default=1, help="number of consecutive seeds to run")
    ap.add_argument("--steps", type=int, default=200000)
    ap.add_argument("--target", type=int, default=11)
    ap.add_argument("--cap", type=int, default=1)
    ap.add_argument("--plateau", type=int, default=5000)
    args = ap.parse_args()
    state = load_state()
    seed = state["next_seed"] if args.seed is None else args.seed
    for s in range(seed, seed + args.seeds):
        t0 = time.time()
        best, used = run(s, args.steps, args.target, args.cap, args.plateau)
        dt = time.time() - t0
        assert verify(best)
        entry = {"seed": s, "steps": used, "seconds": round(dt, 2), "rank": len(best),
                 "cap": args.cap, "plateau": args.plateau}
        print(json.dumps(entry), flush=True)
        state["log"].append(entry)
        state["next_seed"] = max(state["next_seed"], s + 1)
        if state["best_rank"] is None or len(best) < state["best_rank"]:
            state["best_rank"] = len(best)
            state["best"] = [list(map(list, t)) for t in best]
            write_scheme(best, OUT)
            print("wrote %s (rank %d)" % (OUT, len(best)), flush=True)
        save_state(state)
        if state["best_rank"] <= args.target:
            break


if __name__ == "__main__":
    main()
