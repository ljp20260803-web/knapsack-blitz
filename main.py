import os
import sys
from bisect import bisect_right

def solve_one(items, W):
    # items: list of (w, v) with 0 < w <= W, v > 0
    n = len(items)
    if n == 0 or W <= 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    # costs
    cost_cap = n * (W + 1) if W <= 2000000 else 10**30
    cost_val = n * (total_v + 1) if total_v <= 2000000 else 10**30
    # meet in the middle for small n when both DPs are expensive
    if n <= 30 and cost_cap > 2000000 and cost_val > 2000000:
        return mitm(items, W)
    if cost_cap <= cost_val and cost_cap <= 2000000:
        return dp_cap(items, W)
    if cost_val <= 2000000:
        return dp_val(items, W, total_v)
    if n <= 34:
        return mitm(items, W)
    # fallback: Pareto frontier (exact, pruned)
    return pareto(items, W)

def dp_cap(items, W):
    dp = [0] * (W + 1)
    for wi, vi in items:
        # new list from old dp: 0/1, list comprehension is faster than a Python for-loop
        # dp[i] for i<wi unchanged
        old = dp
        dp = old[:wi] + [a if a >= b else b for a, b in zip(old[wi:], (x + vi for x in old[:W + 1 - wi]))]
        # the zip above: for i in wi..W, candidate = old[i-wi]+vi
    return dp[W]

def dp_val(items, W, total_v):
    INF = 10**30
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wi, vi in items:
        old = dp
        # candidate for value j>=vi: old[j-vi]+wi
        dp = old[:vi] + [a if a <= b else b for a, b in zip(old[vi:], (x + wi for x in old[:total_v + 1 - vi]))]
    best = 0
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            best = v
            break
    return best

def pareto(items, W):
    ws = [0]
    vs = [0]
    for wi, vi in items:
        # new pairs
        nws = []
        nvs = []
        for w, v in zip(ws, vs):
            nw = w + wi
            if nw <= W:
                nws.append(nw)
                nvs.append(v + vi)
        if not nws:
            continue
        # merge ws/vs with nws/nvs (both sorted by weight, values increasing)
        mws = []
        mvs = []
        i = j = 0
        a = len(ws); b = len(nws)
        while i < a or j < b:
            if j >= b or (i < a and ws[i] <= nws[j]):
                w = ws[i]; v = vs[i]; i += 1
            else:
                w = nws[j]; v = nvs[j]; j += 1
            if mws and mws[-1] == w:
                if v > mvs[-1]:
                    mvs[-1] = v
                continue
            mws.append(w); mvs.append(v)
        # prune dominated: keep strictly increasing values
        ws = []
        vs = []
        best = -1
        for w, v in zip(mws, mvs):
            if v > best:
                ws.append(w); vs.append(v); best = v
        # early exit if frontier covers all weight? no
    return vs[-1] if vs else 0

def _subsets(items):
    # returns pruned (weight, value) list sorted by weight, values increasing
    pairs = [(0, 0)]
    for wi, vi in items:
        new = [(w + wi, v + vi) for w, v in pairs]
        pairs = pairs + new
    pairs.sort()
    pruned = []
    best = -1
    for w, v in pairs:
        if v > best:
            pruned.append((w, v)); best = v
    return pruned

def mitm(items, W):
    n = len(items)
    half = n // 2
    left = _subsets(items[:half])
    right = _subsets(items[half:])
    # right: weights sorted, values increasing; for a given remaining capacity, best value is at bisect
    rw = [w for w, _ in right]
    rv = [v for _, v in right]
    best = 0
    for w, v in left:
        if w > W:
            continue
        rem = W - w
        idx = bisect_right(rw, rem) - 1
        if idx >= 0:
            tot = v + rv[idx]
            if tot > best:
                best = tot
    return best

def main():
    # locate input: /input/<id>.in (grader), else argv[1], else stdin file
    inp = None
    outp = None
    if os.path.isdir('/input'):
        files = sorted(os.listdir('/input'))
        if files:
            name = files[0]
            inp = os.path.join('/input', name)
            stem = name.rsplit('.', 1)[0]
            os.makedirs('/output', exist_ok=True)
            outp = os.path.join('/output', stem + '.out')
    if inp is None:
        if len(sys.argv) > 1:
            inp = sys.argv[1]
            outp = sys.argv[2] if len(sys.argv) > 2 else None
        else:
            data = sys.stdin.buffer.read().split()
            return solve_data(data, None)
    with open(inp, 'rb') as f:
        data = f.read().split()
    return solve_data(data, outp)

def solve_data(data, outp):
    if not data:
        ans = []
    else:
        it = iter(data)
        t = int(next(it))
        ans = []
        for _ in range(t):
            try:
                n = int(next(it)); W = int(next(it))
            except StopIteration:
                break
            items = []
            for _i in range(n):
                try:
                    w = int(next(it)); v = int(next(it))
                except StopIteration:
                    break
                if w <= W and v > 0:
                    items.append((w, v))
            ans.append(str(solve_one(items, W)))
    out = '\n'.join(ans)
    if ans:
        out += '\n'
    if outp:
        with open(outp, 'w') as f:
            f.write(out)
    else:
        sys.stdout.write(out)
    return 0

if __name__ == '__main__':
    main()
