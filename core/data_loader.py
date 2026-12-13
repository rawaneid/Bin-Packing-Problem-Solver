"""Load the official test cases from data/*.csv (columns: instance_id, bin_capacity, item_count, items)."""
import ast
import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATASETS = ("small", "medium", "large")


def available_datasets():
    return [name for name in DATASETS if (DATA_DIR / f"{name}_instances.csv").is_file()]


def load_instances(name):
    """Return [{'id', 'capacity', 'items'}, ...]. Raises ValueError if a row is inconsistent."""
    path = DATA_DIR / f"{name}_instances.csv"
    instances = []
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            items = ast.literal_eval(row["items"])
            capacity = int(row["bin_capacity"])
            if len(items) != int(row["item_count"]):
                raise ValueError(f"{path.name}: {row['instance_id']} says {row['item_count']} items but lists {len(items)}.")
            instances.append({"id": row["instance_id"], "capacity": capacity, "items": [int(x) for x in items]})
    return instances
