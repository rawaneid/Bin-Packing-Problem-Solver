# Bin Packing Problem Solver

Solves the Bin Packing Problem with Backtracking, a Genetic Algorithm and a Memetic Algorithm (AI310 & CS361).

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Use

- Sidebar: enter item sizes and bin capacity, or load an example. Algorithm parameters are under Advanced settings.
- Solve: run one algorithm and see its bins.
- Compare: run all three, or benchmark a whole test set.

## Folders

- `backtracking/`, `genetic_algorithm/`, `memetic_algorithm/`: the algorithms
- `core/`: shared input checks, result format and data loading
- `ui/`: charts
- `data/`: small, medium and large test cases

## Tests (from the project root)

```bash
python -m backtracking.test_solver
python -m backtracking.optimal_test
```
