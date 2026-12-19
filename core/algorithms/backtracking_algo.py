# Adapter: connects backtracking/solver.py to the shared interface (the solver is not modified).
import time

from ..result import build_result
from backtracking.solver import backtracking as _solver

from .base import AlgorithmSpec, ParamSpec, default_of

KEY, LABEL = "backtracking", "Backtracking"


def run(items, capacity, params):
    stats = {}
    start = time.perf_counter()
    bins = _solver(
        list(items), capacity,
        time_limit=params["time_limit"],
        stats=stats,
        use_pruning=params["use_pruning"],
        improved=params["improved"],
    )
    elapsed = time.perf_counter() - start

    timed_out = stats["timed_out"]
    if timed_out:
        note = "The time limit was reached before the search finished, so this is the best solution found so far."
    else:
        note = "The search finished within the time limit."
    return build_result(
        KEY, LABEL, items, capacity, bins, elapsed, params,
        proven_optimal=bool(stats["optimal"]) and not timed_out,
        proof_note=("Optimal: the search finished and proved that no solution uses fewer bins." if not timed_out else note),
        extras={"nodes_explored": stats["nodes"], "timed_out": timed_out, "solver_lower_bound": stats["lower_bound"]},
    )


SPEC = AlgorithmSpec(
    key=KEY,
    label=LABEL,
    description=("Exact search: places items one by one, tries every bin that fits (or opens a new one) and "
                 "backtracks. Pruning cuts branches that cannot beat the best solution found."),
    params=(
        ParamSpec("use_pruning", "Use pruning", "bool", default_of(_solver, "use_pruning"),
                  help="Sort items in decreasing order and cut branches using the best solution and the lower bound."),
        ParamSpec("improved", "Improved pruning", "bool", default_of(_solver, "improved"), depends_on=("use_pruning", True),
                  help="Exact-fit rule, stronger L2 lower bound and best-first bin ordering. Needs pruning."),
        ParamSpec("time_limit", "Time limit (seconds)", "optional_float", 10.0, min=0.1, max=3600.0, step=1.0,
                  toggle_label="Limit the running time", on_value=10.0,
                  help="Without a limit the search can take very long on big instances."),
    ),
    runner=run,
)
