"""Problem definition helpers shared by every algorithm.

Nothing in this file is specific to Backtracking, GA or MA: it only knows what a
Bin Packing *problem* (items + capacity) and a *solution* (a list of bins) are.
"""
from __future__ import annotations

import re
from collections import Counter
from numbers import Integral


# ----------------------------------------------------------------- input ----
def parse_items(text: str) -> list[int]:
    """Turn '4, 3, 5\n2 1' into [4, 3, 5, 2, 1]. Raises ValueError with a clear message."""
    tokens = [t for t in re.split(r"[,\s;]+", text.strip()) if t]
    if not tokens:
        raise ValueError("Enter at least one item size.")
    items = []
    for token in tokens:
        try:
            items.append(int(token))
        except ValueError:
            raise ValueError(
                f"'{token}' is not a whole number. Item sizes must be positive integers "
                "separated by commas."
            ) from None
    return items


def validate_problem(items, capacity) -> None:
    """Raise ValueError if (items, capacity) is not a valid Bin Packing instance."""
    if isinstance(capacity, bool) or not isinstance(capacity, Integral):
        raise ValueError("Bin capacity must be a whole number.")
    if capacity <= 0:
        raise ValueError("Bin capacity must be positive.")
    if len(items) == 0:
        raise ValueError("The item list is empty.")
    for position, size in enumerate(items, start=1):
        if isinstance(size, bool) or not isinstance(size, Integral):
            raise ValueError(f"Item #{position} ({size!r}) must be a whole number.")
        if size <= 0:
            raise ValueError(f"Item sizes must be positive (item #{position} = {size}).")
        if size > capacity:
            raise ValueError(
                f"Item #{position} has size {size}, which is larger than the bin "
                f"capacity ({capacity}), so it can never be packed."
            )


# ---------------------------------------------------------------- bounds ----
def lower_bound(items, capacity) -> int:
    """Simple lower bound: ceil(total size / capacity)."""
    return -(-sum(items) // capacity)


def best_lower_bound(items, capacity) -> int:
    """max(simple bound, Martello-Toth L2 bound from the Backtracking team's solver).

    Both are valid lower bounds on the optimal number of bins, so the maximum is too.
    The import is lazy so `core` never depends on `backtracking` at import time.
    """
    simple = lower_bound(items, capacity)
    try:
        from backtracking.solver import lower_bound_l2
    except Exception:  # backtracking package missing: fall back to the simple bound
        return simple
    return max(simple, lower_bound_l2(list(items), capacity))


# -------------------------------------------------------------- solution ----
def validate_solution(bins, items, capacity) -> list[str]:
    """Return a list of problems (empty list == valid solution).

    Checks: no empty bin, no bin over capacity, every item used exactly once
    (compared as a multiset of sizes, because different items can share a size).
    """
    errors = []
    for number, content in enumerate(bins, start=1):
        if not content:
            errors.append(f"Bin {number} is empty.")
        load = sum(content)
        if load > capacity:
            errors.append(f"Bin {number} is over capacity ({load} > {capacity}).")
    packed = Counter(size for content in bins for size in content)
    expected = Counter(items)
    if packed != expected:
        missing = expected - packed
        extra = packed - expected
        if missing:
            errors.append(f"Items missing from the solution: {sorted(missing.elements())}.")
        if extra:
            errors.append(f"Items that appear too many times or do not exist: {sorted(extra.elements())}.")
    return errors


def utilization(bins, capacity) -> float:
    """Average bin fill in percent: total size / (number of bins * capacity) * 100."""
    if not bins:
        return 0.0
    return sum(sum(content) for content in bins) / (len(bins) * capacity) * 100


def falkenauer_fitness(bins, capacity) -> float:
    """Falkenauer fitness with k = 2: mean over bins of (load / capacity)^2.

    Same formula as memetic_algorithm/fitness.py (a test checks they agree). It is
    used to score solutions from algorithms that do not compute a fitness themselves.
    """
    if not bins:
        return 0.0
    return sum((sum(content) / capacity) ** 2 for content in bins) / len(bins)
