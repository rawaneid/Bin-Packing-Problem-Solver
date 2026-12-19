# Runs the Backtracking solver on example cases and prints the results.

import random
from core import run_algorithm
from backtracking.solver import backtracking

# Prints one result: the bins and their loads, the totals, and the search info.
def show(result, stats):
    print("Algorithm:", result["name"])
    for i, b in enumerate(result["bins"], 1):
        print("  Bin", i, ":", b, "-> load", sum(b))
    print("Bins used:", result["bins_count"], "| Lower bound:", result["lower_bound"])
    print("Utilization: %.2f%%" % result["utilization"])
    print("Valid:", result["valid"])
    print("Nodes explored:", stats["nodes"])
    print("Proven optimal:", stats["optimal"], "| Timed out:", stats["timed_out"])
    print("Time: %.6f seconds" % result["time"])
    print("-" * 50)

# Runs the solver on one case and prints it.
# kwargs go to the solver (use_pruning, time_limit); returns the result and the search info.
def run_case(title, items, capacity, **kwargs):
    stats = {}
    print("Case:", title)
    print("Capacity:", capacity, "| Items:", items)
    result = run_algorithm("Backtracking", backtracking, items, capacity, stats=stats, **kwargs)
    show(result, stats)
    return result, stats

# Runs the same case with and without pruning, to see how many nodes pruning saves.
def compare_pruning(title, items, capacity):
    print("Pruning comparison:", title)
    _, with_pruning = run_case("with pruning", items, capacity, use_pruning=True)
    _, without_pruning = run_case("without pruning", items, capacity, use_pruning=False)
    print("Nodes with pruning:", with_pruning["nodes"])
    print("Nodes without pruning:", without_pruning["nodes"])
    print("=" * 50)

# Checks random cases (200 by default): the solution must be valid, never below the lower bound,
# and pruning must not change the number of bins.
def random_validation(trials=200):
    random.seed(1)
    for _ in range(trials):
        capacity = random.randint(10, 30)
        items = [random.randint(1, capacity) for _ in range(random.randint(1, 9))]
        stats = {}
        result = run_algorithm("Backtracking", backtracking, items, capacity, stats=stats)
        assert result["valid"]
        assert result["bins_count"] >= result["lower_bound"]
        plain = run_algorithm("Plain", backtracking, items, capacity, use_pruning=False)
        assert plain["bins_count"] == result["bins_count"]
    print("Random validation passed:", trials, "cases")


if __name__ == "__main__":
    run_case("PDF example", [4, 3, 5, 4, 1, 2, 4], 8)
    run_case("Perfect fit", [5, 5, 5, 5], 10)
    run_case("One item per bin", [10, 10, 10], 10)
    run_case("Many small items", [1] * 12, 5)
    run_case("Mixed", [7, 5, 4, 4, 3, 3, 2, 2, 1], 10)
    run_case("Single item", [7], 10)
    run_case("Larger with time limit", [random.randint(10, 60) for _ in range(40)], 100, time_limit=3)
    compare_pruning("PDF example", [4, 3, 5, 4, 1, 2, 4], 8)
    compare_pruning("Mixed", [7, 5, 4, 4, 3, 3, 2, 2, 1], 10)
    compare_pruning("Ten items", [9, 8, 7, 6, 5, 4, 3, 3, 2, 2], 12)
    random_validation()
