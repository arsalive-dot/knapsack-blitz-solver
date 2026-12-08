#!/usr/bin/env python3
"""0/1 Knapsack Blitz -- exact solver, fastest method per case.

Reads one batch from /input/<id>.in and writes one answer per case to
/output/<id>.out (the competition's file-based I/O; stdin is closed).
Standard library only, no network, deterministic output.

Per case the solver picks the cheapest exact method the case admits:
  * every usable item fits            -> sum of values
  * n * W small                        -> DP over capacities
  * n * total value small              -> DP over values
  * n <= 30 (small item count)         -> meet in the middle
  * otherwise                          -> exact Pareto-frontier DP
Weights are >= 1, values >= 0, capacities up to 10**18; all answers
are exact optimal integers.
"""

import bisect
import os
import sys

INF = 10 ** 30


def dp_weight(items, W, total_value):
    """Max value for each capacity 0..W. items: list of (weight, value)."""
    dp = [0] * (W + 1)
    for w, v in items:
        # new[c] = max(dp[c], dp[c-w] + v) for c >= w; the right-hand
        # side is built fully before the slice assignment, so dp on the
        # right is always the previous item's table.
        dp[w:] = list(map(max, dp[w:], map(v.__add__, dp[:-w])))
        if dp[W] == total_value:
            break  # every item taken; no better answer exists.
    return dp[W]


def dp_value(items, W, total_value):
    """Min weight achieving each value 0..total_value; answer is the
    largest value whose min weight fits in W."""
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = list(map(min, dp[v:], map(w.__add__, dp[:-v])))
    for value in range(total_value, -1, -1):
        if dp[value] <= W:
            return value
    return 0


def _subsets(part, W):
    subs = [(0, 0)]
    for w, v in part:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    return subs


def meet_in_middle(items, W):
    """Exact meet in the middle for small n."""
    half = len(items) // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    right.sort()
    # Keep only Pareto-optimal (weight, value) pairs: increasing weight
    # with strictly increasing value.
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            rw.append(w)
            rv.append(v)
            best = v
    ans = 0
    for w, v in left:
        i = bisect.bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def pareto(items, W):
    """Exact sparse DP over the Pareto frontier of (weight, value)."""
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(sw + w, sv + v) for sw, sv in frontier if sw + w <= W]
        merged = sorted(frontier + cand)
        new = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                new.append((sw, sv))
                best = sv
        frontier = new
    return frontier[-1][1]


def solve_case(W, items):
    """items: list of (weight, value) as read. Returns max total value."""
    if W == 0:
        return 0
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(usable)
    # Estimated work of each exact method; pick the cheapest one that
    # the case admits. The rules guarantee at least one bound holds.
    best_cost = None
    best_method = None
    if W <= 2000000:
        cost = n * W
        if cost <= 2000000:
            best_cost, best_method = cost, "w"
    if total_v <= 2000000:
        cost = n * total_v
        if cost <= 2000000 and (best_cost is None or cost < best_cost):
            best_cost, best_method = cost, "v"
    if n <= 30:
        cost = 1 << (n // 2 + 1)
        if best_cost is None or cost < best_cost:
            best_cost, best_method = cost, "m"
    if best_method == "w":
        return dp_weight(usable, W, total_v)
    if best_method == "v":
        return dp_value(usable, W, total_v)
    if best_method == "m":
        return meet_in_middle(usable, W)
    return pareto(usable, W)


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        out.append(str(solve_case(W, items)))
    return out


def main():
    in_dir = "/input"
    out_dir = "/output"
    if os.path.isdir(in_dir):
        names = sorted(os.listdir(in_dir))
        if not names:
            return
        in_path = os.path.join(in_dir, names[0])
        with open(in_path, "rb") as f:
            data = f.read()
        stem = os.path.splitext(names[0])[0]
        out_path = os.path.join(out_dir, stem + ".out")
        answers = solve(data)
        payload = ("\n".join(answers) + "\n").encode()
        os.makedirs(out_dir, exist_ok=True)
        tmp_path = out_path + ".tmp"
        with open(tmp_path, "wb") as f:
            f.write(payload)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, out_path)
    else:
        # Local-dev fallback: stdin in, stdout out.
        answers = solve(sys.stdin.buffer.read())
        sys.stdout.write("\n".join(answers) + ("\n" if answers else ""))


if __name__ == "__main__":
    main()
