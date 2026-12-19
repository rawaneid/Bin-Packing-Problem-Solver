# Tests for the Backtracking solver.

import random
from core import run_algorithm
from backtracking.solver import backtracking

# Test 1: small cases where we already know the right answer.
def check_known_cases():
    cases = [
        ("PDF example", [4, 3, 5, 4, 1, 2, 4], 8, 3),
        ("Perfect fit", [5, 5, 5, 5], 10, 2),
        ("One item per bin", [10, 10, 10], 10, 3),
        ("Many small items", [1] * 12, 5, 3),
        ("Lower bound not reachable", [6, 6, 6, 6], 10, 4),
        ("Large and small mix", [7, 7, 7, 3, 3, 3], 10, 3),
    ]
    for title, items, capacity, expected in cases:
        result = run_algorithm("Backtracking", backtracking, items, capacity)
        ok = result["bins_count"] == expected and result["valid"]
        print(title, "| expected:", expected, "| got:", result["bins_count"],
              "| lower bound:", result["lower_bound"], "| OK:", ok)
        assert ok

# Test 2: random cases, we only check that the solution is correct.
def check_random_validity(trials=300):
    random.seed(7)
    for _ in range(trials):
        capacity = random.randint(10, 40)
        items = [random.randint(1, capacity) for _ in range(random.randint(1, 10))]
        result = run_algorithm("Backtracking", backtracking, items, capacity)
        assert result["valid"]
        assert result["bins_count"] >= result["lower_bound"]
    print("Backtracking returned valid solutions for", trials, "random cases")


if __name__ == "__main__":
    check_known_cases()
    print("-" * 50)
    check_random_validity()
