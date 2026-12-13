"""One result format for every algorithm.

Each adapter only collects the raw output of its algorithm; `build_result` then does the
same checks for all of them (validity, lower bound, optimal-vs-feasible), so the UI and the
comparison never have to know which algorithm produced a result.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Optional

from .problem import best_lower_bound, falkenauer_fitness, utilization, validate_solution


@dataclass
class SolverResult:
    algorithm: str                      # registry key: "backtracking" | "genetic" | "memetic"
    label: str
    items: list
    capacity: int
    bins: list                          # item SIZES in each bin
    num_bins: int
    time: float                         # seconds, measured by the algorithm run itself
    lower_bound: int                    # max(ceil(sum/capacity), Martello-Toth L2)
    valid: bool
    validation_errors: list
    status: str                         # "optimal" | "feasible" | "invalid"
    status_detail: str
    fitness: Optional[float]            # Falkenauer fitness (k=2)
    fitness_source: str                 # "algorithm" or "computed from the final solution"
    history: Optional[list]             # best fitness per generation (GA / MA only)
    params: dict
    extras: dict = field(default_factory=dict)

    # ---- derived values ----
    @property
    def loads(self):
        return [sum(b) for b in self.bins]

    @property
    def utilization(self):
        return utilization(self.bins, self.capacity)

    @property
    def gap(self):
        return self.num_bins - self.lower_bound

    def bin_rows(self):
        """One dict per bin: used by the table, the CSV export and the report."""
        return [
            {
                "Bin": i,
                "Items": list(content),
                "Item count": len(content),
                "Used": sum(content),
                "Free": self.capacity - sum(content),
                "Fill %": round(sum(content) / self.capacity * 100, 2),
            }
            for i, content in enumerate(self.bins, start=1)
        ]

    def to_dict(self):
        data = asdict(self)
        data["utilization"] = self.utilization
        return data


def build_result(key, label, items, capacity, bins, elapsed, params, *, fitness=None, history=None,
                 proven_optimal=False, proof_note="", extras=None, bin_indices=None):
    """Validate a raw solution and wrap it in a SolverResult.

    bin_indices: optional bins expressed as item *indices* (Memetic returns these); when given,
    every index 0..n-1 must appear exactly once.
    """
    errors = validate_solution(bins, items, capacity)
    if bin_indices is not None:
        flat = sorted(i for b in bin_indices for i in b)
        if flat != list(range(len(items))):
            errors.append("Item indices are not a permutation of 0..n-1 (an item is missing or duplicated).")
    valid = not errors

    lb = best_lower_bound(items, capacity)
    num_bins = len(bins)

    if fitness is None:
        fitness, fitness_source = falkenauer_fitness(bins, capacity), "computed from the final solution"
    else:
        fitness_source = "algorithm"

    if not valid:
        status, detail = "invalid", "The solution failed validation: " + " ".join(errors)
    elif num_bins == lb:
        status, detail = "optimal", f"Optimal: {num_bins} bins equals the lower bound ({lb}), so no solution can use fewer."
    elif proven_optimal:
        status, detail = "optimal", proof_note or "Optimal: the search finished and proved that no solution uses fewer bins."
    else:
        status = "feasible"
        detail = (f"Feasible, optimality not proven: it uses {num_bins} bins and the lower bound is {lb}, "
                  f"so the true optimum is between {lb} and {num_bins}.")
        if proof_note:
            detail += " " + proof_note

    return SolverResult(
        algorithm=key, label=label, items=list(items), capacity=capacity,
        bins=[list(b) for b in bins], num_bins=num_bins, time=elapsed, lower_bound=lb,
        valid=valid, validation_errors=errors, status=status, status_detail=detail,
        fitness=fitness, fitness_source=fitness_source, history=history,
        params=dict(params), extras=extras or {},
    )
