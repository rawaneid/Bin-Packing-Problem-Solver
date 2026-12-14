"""Legacy helper used by the Backtracking team's tests and notebooks.

backtracking/solver.py, test_solver.py, optimal_test.py and both notebooks do
`from core import run_algorithm, lower_bound`, but that module was never committed.
This file re-creates it from how it is used there:

    run_algorithm(name, func, items, capacity, **kwargs) -> dict with the keys
    name, bins, bins_count, lower_bound, utilization (percent), valid, time

and invalid inputs raise ValueError.
"""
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
