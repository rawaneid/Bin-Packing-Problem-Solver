import sys
import math
import time
from core import lower_bound


def lower_bound_l2(items, capacity):
    # Martello-Toth L2 bound: never weaker than ceil(sum / capacity)
    best = lower_bound(items, capacity)
    half = capacity / 2
    for k in {0} | {x for x in items if x <= capacity // 2}:
        n1 = [x for x in items if x > capacity - k]
        n2 = [x for x in items if capacity - k >= x > half]
        n3 = [x for x in items if half >= x >= k]
        free = len(n2) * capacity - sum(n2)
        extra = max(0, math.ceil((sum(n3) - free) / capacity))
        best = max(best, len(n1) + len(n2) + extra)
    return best


def backtracking(items, capacity, time_limit=None, stats=None, use_pruning=True, improved=True):
    n = len(items)
    sys.setrecursionlimit(max(sys.getrecursionlimit(), n + 100))
    improved = improved and use_pruning

    if use_pruning:
        # Ordering items by size is a search-ordering choice, not a separate
        # packing algorithm. The initial upper bound is the valid trivial
        # solution with one item per bin.
        items = sorted(items, reverse=True)
    else:
        items = list(items)
    best_bins = [[x] for x in items]
    best_count = len(best_bins)

    lb = lower_bound_l2(items, capacity) if improved else lower_bound(items, capacity)

    suffix = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix[i] = suffix[i + 1] + items[i]

    bins = []
    remaining = []
    info = {"nodes": 0, "timed_out": False}
    start = time.perf_counter()

    def backtrack(index):
        nonlocal best_bins, best_count

        if info["timed_out"]:
            return
        info["nodes"] += 1

        if time_limit is not None and time.perf_counter() - start > time_limit:
            info["timed_out"] = True
            return

        if index == n:
            if len(bins) < best_count:
                best_bins = [list(b) for b in bins]
                best_count = len(bins)
            return

        if use_pruning:
            if best_count == lb:
                return
            if len(bins) >= best_count:
                return
            deficit = suffix[index] - sum(remaining)
            extra = math.ceil(deficit / capacity) if deficit > 0 else 0
            if len(bins) + extra >= best_count:
                return

        item = items[index]
        candidates = [j for j in range(len(bins)) if remaining[j] >= item]
        exact_fit_used = False

        if improved:
            exact = [j for j in candidates if remaining[j] == item]
            if exact:
                # an item that fills a bin exactly is always safe to place there
                candidates = exact[:1]
                exact_fit_used = True
            candidates.sort(key=lambda j: remaining[j])

        tried = set()
        for j in candidates:
            if use_pruning:
                if remaining[j] in tried:
                    continue
                tried.add(remaining[j])
            bins[j].append(item)
            remaining[j] -= item
            backtrack(index + 1)
            remaining[j] += item
            bins[j].pop()
            if info["timed_out"]:
                return
            if use_pruning and best_count == lb:
                return

        if exact_fit_used:
            return
        if not use_pruning or len(bins) + 1 < best_count:
            bins.append([item])
            remaining.append(capacity - item)
            backtrack(index + 1)
            remaining.pop()
            bins.pop()

    backtrack(0)

    if stats is not None:
        stats["nodes"] = info["nodes"]
        stats["timed_out"] = info["timed_out"]
        stats["lower_bound"] = lb
        stats["optimal"] = (best_count == lb) or (not info["timed_out"])

    return best_bins