# Helpers shared by every algorithm.
# They only know what a problem (items + capacity) and a solution (a list of bins) are.

from __future__ import annotations

import re
from collections import Counter
from numbers import Integral


# INPUT
def parse_items(text: str) -> list[int]:
    # turns text like "4, 3, 5" into a list of ints; bad input raises ValueError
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
    # raises ValueError if the items or the capacity are not a valid instance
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


# BOUNDS
def lower_bound(items, capacity) -> int:
    # simple lower bound: ceil(total size / capacity)
    return -(-sum(items) // capacity)


def best_lower_bound(items, capacity) -> int:
    # best of the simple bound and the L2 bound from the Backtracking solver
    # the import is inside the function so core doesn't depend on backtracking at import time
    simple = lower_bound(items, capacity)
    try:
        from backtracking.solver import lower_bound_l2
    except Exception:  # backtracking package missing: fall back to the simple bound
        return simple
    return max(simple, lower_bound_l2(list(items), capacity))


# SOLUTION
def validate_solution(bins, items, capacity) -> list[str]:
    # returns a list of problems (empty list = valid solution)
    # checks: no empty bin, no bin over capacity, every item used exactly once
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
    # average bin fill in percent
    if not bins:
        return 0.0
    return sum(sum(content) for content in bins) / (len(bins) * capacity) * 100
