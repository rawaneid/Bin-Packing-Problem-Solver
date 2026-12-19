# Helper for the Backtracking's tests and notebooks (the original file was never committed).
# run_algorithm(name, func, items, capacity, **kwargs) returns a dict with: name, bins, bins_count, lower_bound, utilization (%), valid, time
#Bad input raises ValueError

import time

from .problem import lower_bound, utilization, validate_problem, validate_solution


def run_algorithm(name, func, items, capacity, **kwargs):
    validate_problem(items, capacity)
    start = time.perf_counter()
    bins = func(items, capacity, **kwargs)
    elapsed = time.perf_counter() - start
    return {
        "name": name,
        "bins": bins,
        "bins_count": len(bins),
        "lower_bound": lower_bound(items, capacity),
        "utilization": utilization(bins, capacity),
        "valid": not validate_solution(bins, items, capacity),
        "time": elapsed,
    }
