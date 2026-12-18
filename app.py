"""Bin Packing Solver: Backtracking, Genetic and Memetic algorithms.

Run with:  streamlit run app.py
"""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from core import best_lower_bound, parse_items, validate_problem
from core.algorithms import ALGORITHMS, solve
from core.data_loader import available_datasets, load_instances
from ui import charts

PER_PAGE = 25
EXAMPLES = {"Project example": {"items": [4, 3, 5, 4, 1, 2, 4], "capacity": 8}}
for name in available_datasets():
    for inst in load_instances(name):
        EXAMPLES[f"{name.capitalize()}: {inst['id']}"] = inst


def label(key):
    return ALGORITHMS[key].label


def load_example():
    case = EXAMPLES[st.session_state["example"]]
    st.session_state["items_text"] = ", ".join(map(str, case["items"]))
    st.session_state["capacity"] = case["capacity"]


def settings(spec):
    """Widgets for one algorithm, built from its parameter list."""
    values = {}
    for p in spec.params:
        key = f"{spec.key}.{p.key}"
        locked = bool(p.depends_on) and values.get(p.depends_on[0]) != p.depends_on[1]
        if p.kind == "bool":
            values[p.key] = st.checkbox(p.label, value=p.default, key=key, help=p.help or None, disabled=locked)
        elif p.kind == "int":
            values[p.key] = st.number_input(p.label, p.min, p.max, p.default, p.step or 1, key=key, help=p.help or None)
        elif p.kind == "float":
            values[p.key] = st.slider(p.label, float(p.min), float(p.max), float(p.default), float(p.step), key=key)
        elif p.kind == "choice":
            values[p.key] = st.selectbox(p.label, p.choices, p.choices.index(p.default), key=key)
        else:  # optional_int / optional_float: a checkbox switches the value on
            number = int if p.kind == "optional_int" else float
            values[p.key] = None
            if st.checkbox(p.toggle_label, value=p.default is not None, key=key + ".on", help=p.help or None):
                start = p.default if p.default is not None else p.on_value
                values[p.key] = st.number_input(p.label, number(p.min), number(p.max), number(start),
                                                number(p.step or 1), key=key)
    return values


def run(keys):
    for key in keys:
        try:
            with st.spinner(f"Running {label(key)}..."):
                st.session_state["results"][key] = solve(key, items, capacity, params[key])
        except ValueError as err:
            st.session_state["results"].pop(key, None)
            st.error(f"{label(key)}: {err}")


def current_results():
    """Only results that belong to the problem now in the sidebar."""
    return {k: r for k, r in st.session_state["results"].items() if (r.items, r.capacity) == (items, capacity)}


def show(fig):
    if fig is not None:
        st.pyplot(fig)
        plt.close(fig)


def show_bins(r, where):
    first = 0
    if r.num_bins > PER_PAGE:
        pages = -(-r.num_bins // PER_PAGE)
        page = st.number_input(f"Page (of {pages})", 1, pages, 1, key=f"page.{where}.{r.algorithm}")
        first = (page - 1) * PER_PAGE
    show(charts.bins_columns(r, first=first, count=PER_PAGE))


def summary(r):
    a, b, c = st.columns(3)
    a.metric("Bins used", r.num_bins)
    b.metric("Time", f"{r.time:.3f} s")
    c.metric("Average fill", f"{r.utilization:.1f}%")
    if not r.valid:
        st.error("Invalid solution: " + " ".join(r.validation_errors))
    elif r.status == "optimal":
        st.success(r.status_detail)
    else:
        st.info(r.status_detail)


st.set_page_config(page_title="Bin Packing Solver", page_icon="📦", layout="wide")
st.session_state.setdefault("items_text", "4, 3, 5, 4, 1, 2, 4")
st.session_state.setdefault("capacity", 8)
st.session_state.setdefault("results", {})

with st.sidebar:
    st.header("Problem")
    st.selectbox("Load an example", list(EXAMPLES), key="example", on_change=load_example)
    st.text_area("Item sizes", key="items_text", help="Whole numbers separated by commas or spaces.")
    capacity = int(st.number_input("Bin capacity", min_value=1, step=1, key="capacity"))
    try:
        items = parse_items(st.session_state["items_text"])
        validate_problem(items, capacity)
        st.caption(f"{len(items)} items. At least {best_lower_bound(items, capacity)} bins are needed.")
    except ValueError as err:
        items = None
        st.error(str(err))
    st.subheader("Advanced settings")
    params = {}
    for key, spec in ALGORITHMS.items():
        with st.expander(spec.label):
            params[key] = settings(spec)

st.markdown("<style>.block-container{padding-top:2.5rem}</style>", unsafe_allow_html=True)
st.header("📦 Bin Packing Solver")
st.caption("Pack all items into as few bins as possible.")
if "started" not in st.session_state and items is not None:  # show a solution as soon as the app opens
    st.session_state["started"] = True
    run(["backtracking"])
solve_tab, compare_tab = st.tabs(["Solve", "Compare"])

with solve_tab:
    chosen = st.segmented_control("Algorithm", list(ALGORITHMS), default="backtracking",
                                  format_func=label) or "backtracking"
    st.caption(ALGORITHMS[chosen].description)
    if st.button("Run", type="primary", disabled=items is None):
        run([chosen])
    r = current_results().get(chosen)
    if r:
        summary(r)
        show_bins(r, "solve")
        if r.history:  # GA / MA: the convergence graph of this run
            show(charts.convergence_chart([r]))
        table = pd.DataFrame(r.bin_rows())
        table["Items"] = table["Items"].apply(lambda xs: ", ".join(map(str, xs)))
        with st.expander("Bin details"):
            st.dataframe(table, hide_index=True)
            st.download_button("Download CSV", table.to_csv(index=False), f"{chosen}_bins.csv", "text/csv")
    else:
        st.caption("Press Run to see the solution.")

with compare_tab:
    if st.button("Run all three", type="primary", disabled=items is None):
        run(ALGORITHMS)
    results = [current_results()[k] for k in ALGORITHMS if k in current_results()]
    if results:
        fewest = min(r.num_bins for r in results)
        winners = ", ".join(r.label for r in results if r.num_bins == fewest)
        st.success(f"Fewest bins: {fewest} ({winners}).")
        frame = pd.DataFrame([{
            "Algorithm": r.label, "Bins": r.num_bins, "Lower bound": r.lower_bound, "Time (s)": round(r.time, 4),
            "Fitness": None if r.fitness is None else round(r.fitness, 4), "Average fill %": round(r.utilization, 1),
            "Result": r.status.capitalize()} for r in results])
        st.dataframe(frame, hide_index=True)
        st.download_button("Download comparison (CSV)", frame.to_csv(index=False), "comparison.csv", "text/csv")
        show(charts.comparison_chart(results))
        show(charts.convergence_chart(results))
        st.subheader("Solutions")
        for r in results:
            st.markdown(f"**{r.label}: {r.num_bins} bins**")
            show_bins(r, "compare")
    else:
        st.caption("Press Run all three to compare the algorithms on this problem.")

    with st.expander("Benchmark on a whole test set"):
        sets = available_datasets()
        bench_set = st.selectbox("Test set", sets, format_func=str.capitalize)
        if st.button("Run benchmark", disabled=not sets):
            instances, rows = load_instances(bench_set), []
            bar = st.progress(0.0)
            for n, inst in enumerate(instances, start=1):
                for key in ALGORITHMS:
                    try:
                        r = solve(key, inst["items"], inst["capacity"], params[key])
                        rows.append({"Instance": inst["id"], "Algorithm": r.label, "Bins": r.num_bins,
                                     "Lower bound": r.lower_bound, "Time (s)": round(r.time, 4)})
                    except ValueError as err:
                        st.error(f"{inst['id']}, {label(key)}: {err}")
                bar.progress(n / len(instances))
            st.session_state["bench"] = (bench_set, pd.DataFrame(rows))
        if "bench" in st.session_state:
            name, bench = st.session_state["bench"]
            st.caption(f"Results for the {name} test set.")
            st.dataframe(bench, hide_index=True)
            show(charts.benchmark_chart(bench))
            st.download_button("Download benchmark (CSV)", bench.to_csv(index=False), "benchmark.csv", "text/csv")
