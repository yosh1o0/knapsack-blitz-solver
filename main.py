"""Exact 0/1 knapsack solver (Python 3.13, standard library only).

Reads from standard input: the first line holds T, then for each case
a line with N and W, then N lines of weight and value. Writes one line
per case holding the maximum achievable total value within capacity W.

The answer is always the exact optimum. Per case the solver picks the
cheapest exact strategy for the instance's shape:

- capacity DP when N * W is small,
- value DP (least weight per total value) when N * sum(values) is
  smaller,
- meet-in-the-middle when N is small but both DP tables are huge.

Zero-weight items with positive value are always taken; items heavier
than W are dropped before solving. No network, no files."""

import sys

# Largest DP table (in cells) a strategy may build before the solver
# prefers a cheaper-shaped strategy instead.
DP_BUDGET = 30_000_000


def solve_capacity(items, cap):
    dp = [0] * (cap + 1)
    for w, v in items:
        if w == 0:
            if v:
                dp = [x + v for x in dp]
            continue
        for c in range(cap, w - 1, -1):
            nv = dp[c - w] + v
            if nv > dp[c]:
                dp[c] = nv
    return dp[cap]


def solve_value(items, cap):
    total = sum(v for _, v in items)
    big = cap + 1 + sum(w for w, _ in items)
    dp = [big] * (total + 1)
    dp[0] = 0
    for w, v in items:
        for t in range(total - v, -1, -1):
            nw = dp[t] + w
            if nw < dp[t + v]:
                dp[t + v] = nw
    for t in range(total, -1, -1):
        if dp[t] <= cap:
            return t
    return 0


def solve_mitm(items, cap):
    half = len(items) // 2

    def subsets(part):
        out = [(0, 0)]
        for w, v in part:
            out += [(ww + w, vv + v) for ww, vv in out]
        return out

    left = subsets(items[:half])
    right = subsets(items[half:])
    right.sort()
    pruned = []
    best = -1
    for w, v in right:
        if v > best:
            pruned.append((w, v))
            best = v
    import bisect

    rights_w = [w for w, _ in pruned]
    ans = 0
    for w, v in left:
        if w > cap:
            continue
        i = bisect.bisect_right(rights_w, cap - w) - 1
        if i >= 0:
            cand = v + pruned[i][1]
            if cand > ans:
                ans = cand
    return ans


def solve_case(items, cap):
    base = 0
    kept = []
    for w, v in items:
        if w == 0:
            base += v
        elif w <= cap and v > 0:
            kept.append((w, v))
    if not kept:
        return base
    n = len(kept)
    cost_cap = n * cap
    cost_val = n * sum(v for _, v in kept)
    if cost_cap <= DP_BUDGET and cost_cap <= cost_val:
        return base + solve_capacity(kept, cap)
    if cost_val <= DP_BUDGET:
        return base + solve_value(kept, cap)
    if n <= 44:
        return base + solve_mitm(kept, cap)
    if cost_cap <= cost_val:
        return base + solve_capacity(kept, cap)
    return base + solve_value(kept, cap)


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    t = data[0]
    pos = 1
    out = []
    for _ in range(t):
        n, cap = data[pos], data[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((data[pos], data[pos + 1]))
            pos += 2
        out.append(str(solve_case(items, cap)))
    sys.stdout.write("\n".join(out) + "\n")


main()
