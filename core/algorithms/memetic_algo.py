"""Adapter: memetic_algorithm/memetic_algorithm.py -> unified interface. The MA code is not modified.

run_memetic_algorithm returns bins made of item *indices*; the adapter converts them to item sizes
for the shared format and keeps the indices so build_result can verify every item is used once.
"""
from pathlib import Path

from ..loaders import load_flat_module
from ..result import build_result
from .base import AlgorithmSpec, ParamSpec, default_of

KEY, LABEL = "memetic", "Memetic Algorithm"
FOLDER = Path(__file__).resolve().parents[2] / "memetic_algorithm"

_module = None


def _ma():
    global _module
    if _module is None:
        _module = load_flat_module(FOLDER, "memetic_algorithm")
    return _module


def _d(name):
    return default_of(_ma().run_memetic_algorithm, name)


def run(items, capacity, params):
    p = params
    if len(items) < 2:
        raise ValueError("The Memetic Algorithm needs at least 2 items (its crossover and mutation pick two positions).")
    if p["elite_count"] >= p["pop_size"]: # elite_count must be below pop_size, or no children survive
        raise ValueError("Elite Count must be smaller than Population Size.")
    if p["tournament_size"] > p["pop_size"]:
        raise ValueError("Tournament Size cannot exceed Population Size.")

    raw = _ma().run_memetic_algorithm(
        items=list(items), capacity=capacity,
        pop_size=int(p["pop_size"]), generations=int(p["generations"]),
        mutation_rate=float(p["mutation_rate"]), tournament_size=int(p["tournament_size"]),
        elite_count=int(p["elite_count"]),
        use_local_search=True,                  # local search on = Memetic (off would be the plain GA baseline)
        ls_attempts=int(p["ls_attempts"]),
        patience=None if p["patience"] is None else int(p["patience"]),
        seed=None if p["seed"] is None else int(p["seed"]),
    )
    index_bins = raw["best_bins"]
    size_bins = [[items[i] for i in b] for b in index_bins]
    return build_result(
        KEY, LABEL, items, capacity, size_bins, raw["time"], p,
        fitness=raw["best_fitness"], history=raw["history"], bin_indices=index_bins,
        extras={"generations_run": raw["generations"], "item_indices_per_bin": index_bins},
    )


SPEC = AlgorithmSpec(
    key=KEY,
    label=LABEL,
    description=("Genetic Algorithm + local search: a permutation chromosome is decoded with Best Fit, scored with "
                 "Falkenauer fitness, and every child is improved by swap-based local search. "
                 "The next generation keeps the best parents (elites) plus the best children."),
    params=(
        ParamSpec("pop_size", "Population Size", "int", _d("pop_size"), min=10, max=200, step=10),
        ParamSpec("generations", "Generations", "int", _d("generations"), min=10, max=500, step=10),
        ParamSpec("mutation_rate", "Mutation Rate", "float", _d("mutation_rate"), min=0.0, max=1.0, step=0.05),
        ParamSpec("tournament_size", "Tournament Size", "int", _d("tournament_size"), min=2, max=10,
                  help="Individuals compared in each tournament selection."),
        ParamSpec("elite_count", "Elite Count", "int", _d("elite_count"), min=0, max=100,
                  help="Best parents copied unchanged into the next generation; the rest are the best children."),
        ParamSpec("ls_attempts", "Local Search Attempts", "int", _d("ls_attempts"), min=1, max=50,
                  help="Random swaps tried on every child; a swap is kept only if fitness improves."),
        ParamSpec("patience", "Early stopping (generations)", "optional_int", _d("patience"), min=1, max=500, step=1,
                  toggle_label="Stop early when there is no improvement", on_value=15,
                  help="The algorithm checks for progress every 'patience' generations."),
        ParamSpec("seed", "Random Seed", "optional_int", _d("seed"), min=0, max=999999, step=1,
                  toggle_label="Use a fixed random seed", on_value=42,
                  help="A fixed seed makes a run repeatable and comparisons fairer."),
    ),
    runner=run,
)
