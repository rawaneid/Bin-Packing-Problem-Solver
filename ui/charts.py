"""Dark-navy matplotlib charts for PACKLAB. They only read SolverResult objects / DataFrames."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from .theme import ACCENT, ACCENT_LIGHT, ALGO_COLORS, BORDER, GOOD, MUTED, PANEL, TEXT, WARN

_ITEM = LinearSegmentedColormap.from_list("pl_items", ["#1D4ED8", "#3B82F6", "#93C5FD"])
FREE = "#1A2744"


def _style(fig, *axes):
    fig.patch.set_facecolor(PANEL)
    for ax in axes:
        ax.set_facecolor(PANEL)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(BORDER)
        ax.tick_params(colors=MUTED, labelsize=8.5)
        ax.xaxis.label.set_color(MUTED)
        ax.yaxis.label.set_color(MUTED)
        ax.title.set_color(TEXT)
        ax.grid(axis="y", color=BORDER, alpha=.45, linewidth=.6)
        ax.set_axisbelow(True)


def _legend(ax, **kw):
    leg = ax.legend(frameon=False, fontsize=8.5, **kw)
    for t in leg.get_texts():
        t.set_color(TEXT)


def bins_chart(result, first=0, count=25):
    """One row per bin, one block per item (larger item = lighter blue), free capacity hatched."""
    cap, shown = result.capacity, result.bins[first:first + count]
    fig, ax = plt.subplots(figsize=(10, max(2.2, .46 * len(shown) + 1.1)))
    _style(fig, ax)
    ax.grid(False)
    for row, content in enumerate(shown):
        y, left = len(shown) - 1 - row, 0
        for size in content:
            color = _ITEM(min(size / cap, 1.0))
            ax.barh(y, size, left=left, height=.72, color=color, edgecolor=PANEL, linewidth=1.4)
            if size / cap > .035:
                ax.text(left + size / 2, y, str(size), ha="center", va="center", fontsize=8,
                        color="#0B1220" if size / cap > .45 else "#FFFFFF", fontweight="bold")
            left += size
        free = cap - left
        if free > 0:
            ax.barh(y, free, left=left, height=.72, color=FREE, edgecolor=BORDER, hatch="///", linewidth=.5)
            if free / cap > .1:
                ax.text(left + free / 2, y, f"free {free}", ha="center", va="center", fontsize=7.5, color=MUTED)
        ax.text(cap * 1.012, y, f"{left}/{cap}  {left / cap * 100:.0f}%", va="center", fontsize=8, color=MUTED)
    ax.set_yticks(range(len(shown)))
    ax.set_yticklabels([f"Bin {first + len(shown) - i}" for i in range(len(shown))], fontsize=8.5, color=TEXT)
    ax.set_xlim(0, cap * 1.17)
    ax.set_ylim(-.6, len(shown) - .4)
    ax.axvline(cap, color=ACCENT_LIGHT, linewidth=1.3)
    ax.set_xlabel(f"Capacity used (bin capacity = {cap})")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    return fig


def capacity_chart(result):
    """Used vs remaining capacity of every bin."""
    n, cap = result.num_bins, result.capacity
    used = result.loads
    fig, ax = plt.subplots(figsize=(10, 3.4))
    _style(fig, ax)
    xs = range(1, n + 1)
    ax.bar(xs, used, color=ACCENT, width=.78, label="Used")
    ax.bar(xs, [cap - u for u in used], bottom=used, color=FREE, edgecolor=BORDER, linewidth=.5, width=.78, label="Remaining")
    ax.axhline(cap, color=ACCENT_LIGHT, linewidth=1.2, linestyle="--")
    ax.set_xlabel("Bin")
    ax.set_ylabel("Capacity")
    ax.set_ylim(0, cap * 1.08)
    if n > 40:
        ax.set_xticks(range(0, n + 1, max(1, n // 12)))
    else:
        ax.set_xticks(list(xs))
    _legend(ax, loc="lower right", ncol=2)
    fig.tight_layout()
    return fig


def convergence_chart(results):
    fig, ax = plt.subplots(figsize=(9, 3.6))
    _style(fig, ax)
    drawn = 0
    for r in results:
        if r.history:
            ax.plot(range(len(r.history)), r.history, label=r.label, color=ALGO_COLORS.get(r.algorithm, ACCENT), linewidth=2.2)
            drawn += 1
    if not drawn:
        plt.close(fig)
        return None
    ax.set_xlabel("Generation")
    ax.set_ylabel("Best fitness (Falkenauer, k=2)")
    _legend(ax, loc="lower right")
    fig.tight_layout()
    return fig


def comparison_chart(results):
    """Bins (with the lower bound), execution time and fitness side by side."""
    labels = [r.label.replace(" Algorithm", "") for r in results]
    colors = [ALGO_COLORS.get(r.algorithm, ACCENT) for r in results]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.3))
    _style(fig, *axes)
    a1, a2, a3 = axes
    a1.bar(labels, [r.num_bins for r in results], color=colors, width=.55)
    a1.axhline(results[0].lower_bound, color=WARN, linestyle="--", linewidth=1.4, label=f"Lower bound ({results[0].lower_bound})")
    for i, r in enumerate(results):
        a1.text(i, r.num_bins, str(r.num_bins), ha="center", va="bottom", color=TEXT, fontsize=9)
    a1.set_title("Number of bins", loc="left", fontsize=10, fontweight="bold", color=TEXT)
    a1.set_ylim(0, max(r.num_bins for r in results) * 1.3)  # headroom for the legend
    _legend(a1, loc="upper right")
    a2.bar(labels, [r.time for r in results], color=colors, width=.55)
    for i, r in enumerate(results):
        a2.text(i, r.time, f"{r.time:.3f}s", ha="center", va="bottom", color=TEXT, fontsize=9)
    a2.set_title("Execution time (s)", loc="left", fontsize=10, fontweight="bold", color=TEXT)
    a3.bar(labels, [r.fitness for r in results], color=colors, width=.55)
    for i, r in enumerate(results):
        a3.text(i, r.fitness, f"{r.fitness:.4f}", ha="center", va="bottom", color=TEXT, fontsize=9)
    lo = min(r.fitness for r in results)
    a3.set_ylim(max(0, lo - .15), 1.0)
    a3.set_title("Fitness (higher is better)", loc="left", fontsize=10, fontweight="bold", color=TEXT)
    fig.tight_layout()
    return fig


def items_histogram(items, capacity):
    fig, ax = plt.subplots(figsize=(6, 2.6))
    _style(fig, ax)
    ax.hist(items, bins=min(20, max(5, len(set(items)))), color=ACCENT, edgecolor=PANEL, linewidth=1)
    ax.axvline(capacity, color=ACCENT_LIGHT, linestyle="--", linewidth=1.2)
    ax.set_xlabel("Item size")
    ax.set_ylabel("Items")
    fig.tight_layout()
    return fig


def benchmark_chart(df):
    """Bins per instance, one bar group per algorithm (the lower bound is the dashed marker)."""
    data = df.dropna(subset=["Bins"]) if "Bins" in df else None
    if data is None or data.empty:
        return None
    pivot = data.pivot_table(index="Instance", columns="Algorithm", values="Bins")
    lb = data.groupby("Instance")["Lower bound"].first().reindex(pivot.index)
    fig, ax = plt.subplots(figsize=(10, 3.6))
    _style(fig, ax)
    width = .8 / max(1, len(pivot.columns))
    palette = [ALGO_COLORS["backtracking"], ALGO_COLORS["genetic"], ALGO_COLORS["memetic"]]
    for j, col in enumerate(pivot.columns):
        ax.bar([i + j * width for i in range(len(pivot))], pivot[col], width=width * .92, label=col, color=palette[j % 3])
    ax.scatter([i + width * (len(pivot.columns) - 1) / 2 for i in range(len(pivot))], lb, color=WARN, marker="_", s=420, linewidths=2, label="Lower bound", zorder=5)
    ax.set_xticks([i + width * (len(pivot.columns) - 1) / 2 for i in range(len(pivot))])
    ax.set_xticklabels([str(i).replace("instance_", "#") for i in pivot.index])
    ax.set_ylabel("Bins")
    _legend(ax, loc="upper left", ncol=4)
    fig.tight_layout()
    return fig


_PASTEL = ["#C9B8E8", "#BBD9F7", "#C6E6C3", "#FFD9A8", "#FFF0A6", "#F6BFC3", "#B8CBD6"]


def bins_columns(result, first=0, count=25):
    """Bins as vertical containers, like the figure in the project sheet (same size = same colour)."""
    cap, shown = result.capacity, result.bins[first:first + count]
    n = len(shown)
    fig, ax = plt.subplots(figsize=(11, 4.2))
    fig.patch.set_facecolor(PANEL)
    ax.set_facecolor(PANEL)
    ax.axis("off")
    small = 8 if n > 12 else 11
    for x, content in enumerate(shown):
        bottom = 0
        for size in content:
            ax.bar(x, size, bottom=bottom, width=.66, color=_PASTEL[size % len(_PASTEL)], edgecolor=PANEL, linewidth=1.5)
            if size / cap > .05:
                ax.text(x, bottom + size / 2, str(size), ha="center", va="center", fontsize=small, color="#0B1220")
            bottom += size
        ax.bar(x, cap, width=.66, fill=False, edgecolor=MUTED, linewidth=1.2)
        ax.text(x, -cap * .06, f"Bin {first + x + 1}" if n <= 12 else str(first + x + 1),
                ha="center", va="top", fontsize=small, color=TEXT)
        ax.text(x, cap * 1.03, f"{bottom}/{cap}", ha="center", va="bottom", fontsize=small - 1, color=MUTED)
    half, middle = max(n, 8) / 2, (n - 1) / 2
    ax.set_xlim(middle - half, middle + half)
    ax.set_ylim(-cap * .18, cap * 1.14)
    fig.tight_layout()
    return fig
