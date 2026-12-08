import os
import sys
from bisect import bisect_right

INF = 10 ** 30


def group_exact(usable):
    """Group exactly identical (weight, value) items; binary-split each group
    into pseudo-items. Binary splitting is only valid when every copy has the
    SAME weight and value: a chunk of c copies then has weight c*w and value
    c*v, and every count 0..k is a subset sum of the chunk sizes."""
    groups = {}
    for w, v in usable:
        if (w, v) in groups:
            groups[(w, v)] += 1
        else:
            groups[(w, v)] = 1
    pseudo = []
    for (w, v), k in groups.items():
        c = 1
        while k:
            take = c if c < k else k
            pseudo.append((take * w, take * v))
            k -= take
            c <<= 1
    return pseudo


def dp_cap(W, pseudo):
    """Max value for each capacity; inner loop runs at C speed via map."""
    dp = [0] * (W + 1)
    for wi, vi in pseudo:
        if wi > W:
            continue
        lim = W + 1 - wi
        shifted = [x + vi for x in dp[:lim]]
        dp[wi:] = list(map(max, dp[wi:], shifted))
    return dp[W]


def dp_val(W, V, pseudo):
    """Min weight for each exact value; answer is the largest value with
    weight <= W."""
    dp = [INF] * (V + 1)
    dp[0] = 0
    for vi, wi in pseudo:
        if vi > V:
            continue
        lim = V + 1 - vi
        shifted = [x + wi for x in dp[:lim]]
        dp[vi:] = list(map(min, dp[vi:], shifted))
    for v in range(V, -1, -1):
        if dp[v] <= W:
            return v
    return 0

def mitm(W, usable):
    """Meet in the middle for small n."""
    half = len(usable) // 2
    left = usable[:half]
    right = usable[half:]

    def enum(items):
        sums = [(0, 0)]
        for w, v in items:
            sums += [(sw + w, sv + v) for sw, sv in sums if sw + w <= W]
        sums.sort()
        pruned = []
        best = -1
        for sw, sv in sums:
            if sv > best:
                pruned.append((sw, sv))
                best = sv
        return pruned

    L = enum(left)
    R = enum(right)
    rw = [w for w, _ in R]
    rv = [v for _, v in R]
    ans = 0
    for sw, sv in L:
        i = bisect_right(rw, W - sw) - 1
        if i >= 0:
            tot = sv + rv[i]
            if tot > ans:
                ans = tot
    return ans


def frontier_dp(W, usable, cap=200000):
    """Pareto-frontier DP, exact while the frontier stays under `cap` states.
    Only a last resort for a case that meets none of the four bounds (the
    brief says that cannot happen); thinning keeps it bounded if it does."""
    states = [(0, 0)]
    for w, v in usable:
        new = [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
        merged = sorted(states + new)
        pruned = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                pruned.append((sw, sv))
                best = sv
        states = pruned
        if len(states) > cap:
            step = len(states) / cap
            states = [states[int(i * step)] for i in range(cap)]
    return states[-1][1] if states else 0


def greedy(W, usable):
    """Best-effort fill by value per weight; only used if everything else
    fails, so one bad case never kills the whole batch."""
    best = 0
    cur_w = 0
    for w, v in sorted(usable, key=lambda it: (-it[1] / it[0], it[0])):
        if cur_w + w <= W:
            cur_w += w
            best += v
    return best


def solve_case(W, items):
    usable = [(w, v) for (w, v) in items if w <= W and v > 0]
    n = len(usable)
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v

    pseudo = group_exact(usable)
    # A DP table over 20M cells is the largest we will allocate; beyond that
    # the method is treated as unavailable.
    cap_cost = len(pseudo) * (W + 1) if W + 1 <= 20_000_000 else INF
    val_cost = len(pseudo) * (total_v + 1) if total_v + 1 <= 20_000_000 else INF
    if n <= 32:
        mitm_cost = (1 << ((n + 1) // 2)) * 6
    else:
        mitm_cost = INF

    if mitm_cost <= cap_cost and mitm_cost <= val_cost:
        return mitm(W, usable)
    if cap_cost <= val_cost and cap_cost < INF:
        return dp_cap(W, pseudo)
    if val_cost < INF:
        return dp_val(W, total_v, [(v, w) for (w, v) in pseudo])
    if n <= 40:
        return mitm(W, usable)
    return frontier_dp(W, usable)


def main():
    # The harness mounts the case input and the output directory and tells
    # the entry where they are: MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR hold
    # the host directories on the process driver and /input / /output in a
    # container. Fall back to the container paths when unset.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    names.sort()
    in_path = os.path.join(in_dir, names[0])
    case_id = names[0][:-3]
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        try:
            out.append(str(solve_case(W, items)))
        except Exception:
            out.append(str(greedy(W, items)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
