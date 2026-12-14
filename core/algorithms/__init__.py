"""Algorithm registry: the only place the UI looks at to know what can be run."""
from . import backtracking_algo, genetic_algo, memetic_algo
from .base import AlgorithmSpec, AlgorithmUnavailable, ParamSpec  # noqa: F401
from ..problem import validate_problem

# Order = order shown in the interface.
ALGORITHMS = {spec.key: spec for spec in (backtracking_algo.SPEC, genetic_algo.SPEC, memetic_algo.SPEC)}


def get_algorithm(key):
    return ALGORITHMS[key]


def solve(key, items, capacity, params=None):
    """Validate the problem, fill in default parameters, run the algorithm, return a SolverResult."""
    spec = ALGORITHMS[key]
    if not spec.available:
        raise AlgorithmUnavailable(spec.unavailable_reason)
    validate_problem(items, capacity)
    full_params = {**spec.defaults(), **(params or {})}
    return spec.runner(list(items), capacity, full_params)
