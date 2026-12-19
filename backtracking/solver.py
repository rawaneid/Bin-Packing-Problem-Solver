# Exact solver for Bin Packing: places the items one by one, tries the bins that fit (or opens a new one) and backtracks.
# The result is optimal if it reaches the lower bound, or if the search finishes before the time limit.
import sys
import math
import time
from core import lower_bound


# Better lower bound (Martello-Toth L2): never weaker than ceil(sum / capacity).
def lower_bound_l2(items, capacity):
    best = lower_bound(items, capacity)
    half = capacity / 2
    # try k = 0 and every item size up to half a bin
    for k in {0} | {x for x in items if x <= capacity // 2}:
        n1 = [x for x in items if x > capacity - k]            # so big that no item of size k or more fits next to it
        n2 = [x for x in items if capacity - k >= x > half]    # more than half a bin (and not in n1): no two of them share a bin
        n3 = [x for x in items if half >= x >= k]              # items from k up to half a bin: they can use the free space of the n2 bins
        free = len(n2) * capacity - sum(n2)                    # free space left in the n2 bins
        extra = max(0, math.ceil((sum(n3) - free) / capacity))  # new bins for what does not fit in that space
        best = max(best, len(n1) + len(n2) + extra)
    return best


# time_limit: stop after this many seconds. stats: a dict that gets the search info.
# use_pruning: cut branches that cannot win. improved: extra rules (needs pruning).
def backtracking(items, capacity, time_limit=None, stats=None, use_pruning=True, improved=True):
    n = len(items)
    # the search goes one level deeper for every item, so allow enough recursion
    sys.setrecursionlimit(max(sys.getrecursionlimit(), n + 100))
    improved = improved and use_pruning

    # with pruning: biggest items first (this only changes the search order)
    if use_pruning:
        items = sorted(items, reverse=True)
    else:
        items = list(items)
    # first best solution = one item per bin (valid because every item fits in a bin)
    best_bins = [[x] for x in items]
    best_count = len(best_bins)

    # lower bound on the number of bins (L2 if improved, else the simple one); reaching it means optimal
    lb = lower_bound_l2(items, capacity) if improved else lower_bound(items, capacity)

    # suffix[i] = total size of the items from position i to the end
    suffix = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix[i] = suffix[i + 1] + items[i]

    bins = []         # items inside each open bin
    remaining = []    # free space of each open bin
    info = {"nodes": 0, "timed_out": False}   # nodes visited, and whether the time ran out
    start = time.perf_counter()

    # places the item at position `index`, then does the same for the items after it
    def backtrack(index):
        nonlocal best_bins, best_count

        # stop everything once the time limit was hit
        if info["timed_out"]:
            return
        info["nodes"] += 1

        # check the time limit
        if time_limit is not None and time.perf_counter() - start > time_limit:
            info["timed_out"] = True
            return

        # all items placed: keep this solution if it uses fewer bins
        if index == n:
            if len(bins) < best_count:
                best_bins = [list(b) for b in bins]
                best_count = len(bins)
            return

        # pruning: give up branches that cannot beat the best solution
        if use_pruning:
            if best_count == lb:
                return
            if len(bins) >= best_count:
                return
            # size still to place minus the free space in open bins = size that must go into new bins
            deficit = suffix[index] - sum(remaining)
            # so at least this many new bins are needed
            extra = math.ceil(deficit / capacity) if deficit > 0 else 0
            if len(bins) + extra >= best_count:
                return

        item = items[index]
        # open bins where the item fits
        candidates = [j for j in range(len(bins)) if remaining[j] >= item]
        exact_fit_used = False

        if improved:
            exact = [j for j in candidates if remaining[j] == item]
            if exact:
                # an item that fills a bin exactly is always safe to place there
                candidates = exact[:1]
                exact_fit_used = True
            # try the fullest bin first
            candidates.sort(key=lambda j: remaining[j])

        # with pruning: bins with the same free space lead to the same bin count, so try only one of each
        tried = set()
        for j in candidates:
            if use_pruning:
                if remaining[j] in tried:
                    continue
                tried.add(remaining[j])
            # put the item in bin j, go on with the next item, then take it out again
            bins[j].append(item)
            remaining[j] -= item
            backtrack(index + 1)
            remaining[j] += item
            bins[j].pop()
            if info["timed_out"]:
                return
            # found the lower bound: nothing better exists, stop searching
            if use_pruning and best_count == lb:
                return

        # the exact fit was used, so there is no need to open a new bin
        if exact_fit_used:
            return
        # open a new bin (with pruning, only if it could still beat the best)
        if not use_pruning or len(bins) + 1 < best_count:
            bins.append([item])
            remaining.append(capacity - item)
            backtrack(index + 1)
            remaining.pop()
            bins.pop()

    backtrack(0)

    # send the search info back to the caller
    if stats is not None:
        stats["nodes"] = info["nodes"]
        stats["timed_out"] = info["timed_out"]
        stats["lower_bound"] = lb
        # optimal = reached the lower bound, or the search finished without timing out
        stats["optimal"] = (best_count == lb) or (not info["timed_out"])

    return best_bins
