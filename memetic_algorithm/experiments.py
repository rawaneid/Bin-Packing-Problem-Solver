
# 1. IMPORT LIBRARIES
import ast
import csv
import os
import statistics
import sys

import matplotlib.pyplot as plt
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "genetic_algorithm"))

from genetic_algorithm import lower_bound
from memetic_algorithm import run_memetic_algorithm
    
#Define project paths 
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
RESULTS = os.path.join(HERE, "results")


#Load dataset instances
def load_instances(size):
    """size = 'small', 'medium' or 'large'."""
    with open(f"{DATA}/{size}_instances.csv", newline="") as f:
        return [{"id": r["instance_id"], "capacity": int(r["bin_capacity"]),
                 "items": ast.literal_eval(r["items"])} for r in csv.DictReader(f)]


# FIRST FIT DECREASING BASELINE
def first_fit_decreasing(items, capacity):
    """Baseline: biggest item first, each into the first bin where it fits. Returns #bins."""
    free = []
    for size in sorted(items, reverse=True):
        for i in range(len(free)):
            if free[i] >= size:
                free[i] -= size
                break
        else:
            free.append(capacity - size)
    return len(free)


# Run multiple experiments and average results
def run_many(instance, n_runs=5, **params):
    """Run the algorithm n_runs times (seeds 0, 1, 2, ...) and average the results."""
    runs = [run_memetic_algorithm(instance["items"], instance["capacity"], seed=s, **params)
            for s in range(n_runs)]
    longest = max(len(r["history"]) for r in runs)  # runs that stopped early are padded
    histories = [r["history"] + [r["history"][-1]] * (longest - len(r["history"])) for r in runs]
    return {"bins": statistics.mean(r["num_bins"] for r in runs),
            "fitness": statistics.mean(r["best_fitness"] for r in runs),
            "generations": statistics.mean(r["generations"] for r in runs),
            "time": statistics.mean(r["time"] for r in runs),
            "history": [statistics.mean(h) for h in zip(*histories)]}


#Compare LOWER BOUND, FFD, GA, AND MA
def compare(instances, n_runs=5, **params):
    """Table: lower bound, FFD, GA and MA on every instance. Also returns the convergence curves."""
    rows, curves = [], {}
    for inst in instances:
        ga = run_many(inst, n_runs, use_local_search=False, **params)
        ma = run_many(inst, n_runs, use_local_search=True, **params)
        curves[inst["id"]] = {"GA": ga["history"], "MA": ma["history"]}
        rows.append({"instance": inst["id"], "items": len(inst["items"]),
                     "lower_bound": lower_bound(inst["items"], inst["capacity"]),
                     "FFD": first_fit_decreasing(inst["items"], inst["capacity"]),
                     "GA_bins": ga["bins"], "GA_fitness": round(ga["fitness"], 4), "GA_time": round(ga["time"], 2),
                     "MA_bins": ma["bins"], "MA_fitness": round(ma["fitness"], 4), "MA_time": round(ma["time"], 2)})
    return pd.DataFrame(rows), curves


# Study the effects of changing algorithm parameters (by changing ONE parameter and keep the rest fixed)
def study(instance, param, values, n_runs=5, algorithms=(("GA", False), ("MA", True)), **fixed):
    
    rows, curves = [], {}
    for name, use_ls in algorithms:
        for value in values:
            r = run_many(instance, n_runs, use_local_search=use_ls, **{**fixed, param: value})
            curves[f"{name} {value}"] = r["history"]
            rows.append({"algorithm": name, param: value, "bins": r["bins"],
                         "fitness": round(r["fitness"], 4), "generations": r["generations"],
                         "time": round(r["time"], 2)})
    return pd.DataFrame(rows), curves


#Generate and save experiment reports and convergence plots
def report(df=None, curves=None, name="result", title=""):
    """Save the table to results/<name>.csv and the convergence plot to results/<name>.png."""
    os.makedirs(RESULTS, exist_ok=True)
    if df is not None:
        df.to_csv(f"{RESULTS}/{name}.csv", index=False)
    if curves:
        for label, history in curves.items():
            plt.plot(history, label=str(label))
        plt.xlabel("Generation")
        plt.ylabel("Best fitness")
        plt.title(title)
        plt.legend()
        plt.grid(alpha=0.3)
        plt.savefig(f"{RESULTS}/{name}.png", dpi=150, bbox_inches="tight")
        plt.show()
    return df


# Generate and save grouped bar charts
def bars(df, x, columns, name, title, ylabel):
    """Grouped bar chart of some columns of a table, saved to results/<name>.png."""
    os.makedirs(RESULTS, exist_ok=True)
    df.plot(x=x, y=columns, kind="bar", title=title, ylabel=ylabel, rot=0, grid=True)
    plt.savefig(f"{RESULTS}/{name}.png", dpi=150, bbox_inches="tight")
    plt.show()
