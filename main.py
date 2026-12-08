"""0/1 Knapsack Blitz -- fastest exact solver (Python 3.13, stdlib only).

Reads the test batch from /input/<id>.in and writes answers to
/output/<id>.out.  Standard input is closed and stdout is not read.

Per case the solver picks the cheapest exact method:
  * all usable items fit            -> sum of values (O(n))
  * DP over capacities              -> n * W cells
  * DP over values (min weight)     -> n * sum(values) cells
  * meet in the middle              -> n <= 30ish, Pareto-pruned halves
  * Pareto-frontier DP              -> defensive fallback only (the rules
    guarantee one of the above always applies)
Usable items are first filtered (weight <= W, value > 0); no dominance
pruning is done, because a dominated item can still be essential to the
optimum.  Both DPs run their inner loop as a single list comprehension
with a walrus-bound candidate (measured ~2x faster than map/max over
slices and faster than an explicit loop on this machine).
"""

import os
from bisect import bisect_right
from itertools import accumulate

INF = 1 << 62


def dp_capacity(items, W):
    """Max value, dp[c] = best value with total weight <= c.

    Items must be sorted by weight ascending so the active window
    (capped at the weight seen so far) stays as small as possible.
    The update dp[c] = max(dp[c], dp[c-w]+v) for c in w..cap runs as one
    list comprehension; zip(dp[w:cap+1], dp) pairs each dp[c] with the
    dp[c-w] from the same (unmodified, since the assignment lands only
    after the comprehension finishes) list, so no second slice copy is
    needed.  The fill step below keeps dp the best-with-weight-<=c.
    """
    dp = [0] * (W + 1)
    seen = 0
    prev_cap = 0
    for w, v in items:
        seen += w
        cap = seen if seen < W else W
        # Newly reached capacities (prev_cap, cap] inherit the best
        # value so far: no subset of the items seen weighs more than
        # prev_cap, so dp[c] = dp[prev_cap] there.  Without this fill
        # those entries would stay 0 and dp would stop being the
        # best-with-weight-<=c.
        if cap > prev_cap:
            dp[prev_cap + 1:cap + 1] = [dp[prev_cap]] * (cap - prev_cap)
        dp[w:cap + 1] = [a if a >= (t := b + v) else t
                         for a, b in zip(dp[w:cap + 1], dp)]
        prev_cap = cap
    return dp[seen if seen < W else W]


def dp_value(items, W, total_v):
    """Min weight to reach each exact value; answer = max value with
    weight <= W.  Items must be sorted by value ascending so the active
    window stays small.  Same single-comprehension update as
    dp_capacity (zip pairs dp[v'] with dp[v'-v] from the unmodified list).
    """
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    seen = 0
    for w, v in items:
        seen += v
        cap = seen if seen < total_v else total_v
        dp[v:cap + 1] = [a if a <= (t := b + w) else t
                         for a, b in zip(dp[v:cap + 1], dp)]
    # m[val] = min weight to reach value >= val (non-decreasing in val).
    mono = list(accumulate(reversed(dp), min))[::-1]
    return bisect_right(mono, W) - 1


def _pareto(items, W):
    """Pareto-optimal (weight, value) pairs for a half, sorted by weight
    with strictly increasing values, all weights <= W."""
    cur = [(0, 0)]
    for w, v in items:
        add = [(a + w, b + v) for a, b in cur if a + w <= W]
        merged = sorted(cur + add)
        pruned = []
        best = -1
        for a, b in merged:
            if b > best:
                pruned.append((a, b))
                best = b
        cur = pruned
    return cur


def mitm(items, W):
    """Meet in the middle with Pareto-pruned halves."""
    half = len(items) // 2
    left = _pareto(items[:half], W)
    right = _pareto(items[half:], W)
    rw = [a for a, _ in right]
    best = 0
    for a, b in left:
        j = bisect_right(rw, W - a) - 1
        if j >= 0:
            tot = b + right[j][1]
            if tot > best:
                best = tot
    return best


def pareto_dp(items, W):
    """General exact fallback: keep the Pareto frontier of (weight,
    value) pairs, built item by item.  Used only when no DP bound and
    no meet-in-the-middle applies (the rules guarantee this never
    happens); it never allocates by W or by total value."""
    cur = [(0, 0)]
    for w, v in items:
        add = [(a + w, b + v) for a, b in cur if a + w <= W]
        merged = sorted(cur + add)
        pruned = []
        best = -1
        for a, b in merged:
            if b > best:
                pruned.append((a, b))
                best = b
        cur = pruned
    return cur[-1][1] if cur else 0


def solve_one(items, W):
    """items: usable (weight <= W) items with value > 0."""
    n = len(items)
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    # NOTE: no dominance pruning.  An item beaten on both weight and
    # value by another item can still be essential: the optimum may use
    # both (e.g. (4,40) and (6,30) with W=10 -> 70 needs both), and the
    # same holds for equal-weight items.  Only value-0 / overweight
    # drops (done by the caller) are safe.
    cap_cells = n * (W + 1) if W <= 2000000 else INF
    val_cells = n * (total_v + 1) if total_v <= 2000000 else INF
    if cap_cells <= val_cells and cap_cells <= 2000000:
        items.sort()  # weight asc: keeps the active DP window smallest
        return dp_capacity(items, W)
    if val_cells <= 2000000:
        items.sort(key=lambda p: p[1])
        return dp_value(items, W, total_v)
    if n <= 34:
        return mitm(items, W)
    # Should not happen: the rules guarantee one of the four bounds
    # (both DPs, meet in the middle, or all-fit).  Fall back to the
    # Pareto frontier, which needs no allocation by W or total value.
    return pareto_dp(items, W)


def main():
    in_dir = "/input"
    out_dir = "/output"
    name = None
    for f in os.listdir(in_dir):
        if f.endswith(".in"):
            name = f
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        if n == 0 or W == 0:
            # Still must skip the (zero) item lines: none / all unusable.
            if n:
                pos += 2 * n
            out.append("0")
            continue
        items = []
        append = items.append
        for _ in range(n):
            w = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if w <= W and v > 0:
                append((w, v))
        out.append(str(solve_one(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(out))
        fh.write("\n")


if __name__ == "__main__":
    main()
