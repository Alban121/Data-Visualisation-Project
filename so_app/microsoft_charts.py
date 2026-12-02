"""Matplotlib figures for the Microsoft ecosystem analysis."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from so_app.population import is_reliable
from so_app.style import pct

COLORS = ("#156073", "#65717D")


def share_bars(table: pd.DataFrame, group: str) -> Figure:
    """Compare zones or years from a table with one row per option and group."""
    fig, axis = plt.subplots(figsize=(8, 3.25), layout="constrained")
    options = table["option"].drop_duplicates().tolist()
    group_values = table[group].drop_duplicates().tolist()
    for group_index, value in enumerate(group_values):
        rows = table.loc[table[group].eq(value)].set_index("option").reindex(options)
        n = int(rows["n_answered"].iloc[0])
        if n == 0:
            continue

        offset = (group_index - (len(group_values) - 1) / 2) * 0.32
        bars = axis.barh(
            [i + offset for i in range(len(options))], rows["share"], height=0.28,
            label=str(value), color=COLORS[group_index],
            hatch="///" if not is_reliable(n) else None,
            edgecolor="#263747", linewidth=0.4,
        )
        labels = [pct(share, 1) for share in rows["share"]]
        axis.bar_label(bars, labels=labels, padding=4, color="#263747", fontsize=9)

    axis.set_yticks(range(len(options)), options)
    axis.invert_yaxis()
    axis.set_xlim(0, 1.12)
    axis.set_xticks([0, 0.25, 0.5, 0.75, 1])
    axis.xaxis.set_major_formatter(PercentFormatter(1))
    axis.set_xlabel("Share of respondents to the question")
    axis.xaxis.grid(alpha=0.2)
    axis.set_axisbelow(True)
    axis.spines[["top", "right", "left", "bottom"]].set_visible(False)
    axis.tick_params(length=0)
    if axis.containers:
        axis.legend(loc="lower center", bbox_to_anchor=(0.5, 1), frameon=False, ncols=2)
    return fig
