import os
from bisect import bisect_right


def solve_case(items, cap):
    # Exact answer, cheapest method per case shape (see below).
    # Drop unusable items: too heavy to ever take, or worth nothing.
    usable = [(w, v) for w, v in items if w <= cap and v > 0]
    if not usable:
        return 0
    total_w = sum(w for w, _ in usable)
    total_v = sum(v for _, v in usable)
    if total_w <= cap:
        return total_v
    n = len(usable)
    # Pick the cheapest exact method for this case's shape: DP over
    # capacities, DP over values, or meet-in-the-middle for few items.
    cost_cap = n * (cap + 1)
    cost_val = n * (total_v + 1)
    cost_mitm = (1 << ((n + 1) // 2)) * 8 if n <= 36 else None
    if cost_mitm is not None and cost_mitm <= cost_cap and cost_mitm <= cost_val:
        return meet_in_middle(usable, cap)
    if cost_cap <= cost_val:
        return dp_capacity(usable, cap)
    return dp_value(usable, cap, total_v)


def dp_capacity(items, cap):
    dp = [0] * (cap + 1)
    for w, v in items:
        # Slice-wise max keeps the inner loop in C-level map/max.
        shifted = [x + v for x in dp[: cap + 1 - w]]
        dp[w:] = list(map(max, dp[w:], shifted))
    return dp[cap]


def dp_value(items, cap, total_v):
    inf = cap + 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    reached = 0
    for w, v in items:
        hi = reached + v
        shifted = [x + w for x in dp[: reached + 1]]
        dp[v : hi + 1] = list(map(min, dp[v : hi + 1], shifted))
        reached = hi
    best = 0
    for value in range(total_v, -1, -1):
        if dp[value] <= cap:
            best = value
            break
    return best


def subsets(items):
    pairs = [(0, 0)]
    for w, v in items:
        pairs += [(pw + w, pv + v) for pw, pv in pairs]
    return pairs


def meet_in_middle(items, cap):
    mid = len(items) // 2
    left = subsets(items[:mid])
    right = subsets(items[mid:])
    # Prune right to Pareto-optimal (weight, value) points.
    right.sort()
    pruned_w = []
    pruned_v = []
    best_v = -1
    for w, v in right:
        if v > best_v:
            pruned_w.append(w)
            pruned_v.append(v)
            best_v = v
    best = 0
    for w, v in left:
        if w > cap:
            continue
        idx = bisect_right(pruned_w, cap - w) - 1
        total = v + (pruned_v[idx] if idx >= 0 else 0)
        if total > best:
            best = total
    return best


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(input_dir)) if os.path.isdir(input_dir) else []
    if not names:
        return
    name = names[0]
    with open(os.path.join(input_dir, name), "rb") as f:
        data = list(map(int, f.read().split()))
    answers = []
    pos = 0
    if data:
        t = data[0]
        pos = 1
        for _ in range(t):
            if pos + 1 >= len(data):
                answers.append("0")
                continue
            count, cap = data[pos], data[pos + 1]
            pos += 2
            items = []
            for _ in range(count):
                items.append((data[pos], data[pos + 1]))
                pos += 2
            answers.append(str(solve_case(items, cap)))
    os.makedirs(output_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(output_dir, out_name), "w", encoding="utf-8") as f:
        f.write("\n".join(answers) + ("\n" if answers else ""))


if __name__ == "__main__":
    main()
