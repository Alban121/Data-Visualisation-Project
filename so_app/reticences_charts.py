"""Figures of axis 5 (reluctance towards AI), built with matplotlib. No Streamlit here.

Same five gestures as the other axes (course rules):
1. a title that states the finding, computed from the data so it stays true when filters change;
2. grey for context, one colour for the message (France, or the reasons for avoiding AI);
3. values written on the figure;
4. no frame, no grid, no useless legend;
5. a source line under the figure: source, population and denominator.
Shares resting on fewer than population.MIN_N respondents are drawn hatched and flagged "fragile".
"""

from __future__ import annotations

import textwrap

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch

from so_app import population, reticences
from so_app.style import CONTEXT, CONTEXT_DARK, HIGHLIGHT, TEXT, pct  # noqa: F401  (shared look, re-exported)

SOURCE = "Source: Stack Overflow Developer Survey 2026, question AIAvoid."

plt.rcParams.update(
    {
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "figure.dpi": 110,
    }
)



def _plain(text: object) -> str:
    """Escape "$" so matplotlib draws it as a dollar sign.

    Between two "$", matplotlib reads mathtext: salary groups such as "$40k to $60k" crashed the figure.
    """
    return str(text).replace("$", r"\$")


def _wrap(label: str, width: int = 28) -> str:
    return _plain(textwrap.fill(str(label), width))


def _title(ax: plt.Axes, text: str) -> None:
    """Gesture 1: the title states the finding. Wrapped so it is never cut."""
    ax.set_title(_plain(textwrap.fill(text, 60)), pad=10)


def _finish(fig: plt.Figure, ax: plt.Axes, source_text: str, fragile: bool) -> plt.Figure:
    """Gestures 4 and 5: no ticks on the value axis, source and population under the figure."""
    ax.tick_params(length=0)
    note = f"{SOURCE} {source_text}"
    if fragile:
        note += f" Hatched bars: fewer than {population.MIN_N} respondents, fragile figure."
    fig.text(0.01, 0.005, _plain(textwrap.fill(note, 120)), fontsize=8, color="#777777", ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    return fig


def reasons_title(shares: pd.DataFrame) -> str:
    """Title of figure 1, computed from the data (stays true whatever the filters)."""
    rows = shares[shares["reason"] == reticences.NOT_AVOIDING_LABEL].set_index("Zone")["share"]
    fr, eo = rows.get(population.FRANCE), rows.get(population.WESTERN_EUROPE)
    if fr is None or eo is None:
        return "Reasons for avoiding AI at work"
    if not reticences.gap_is_clear(shares, reticences.NOT_AVOIDING_LABEL):
        return f"No clear gap with Western Europe: {pct(fr)} do not avoid AI in France, {pct(eo)} elsewhere"
    if fr < eo:
        return f"In France, only {pct(fr)} of respondents do not avoid AI, against {pct(eo)} in Western Europe"
    return f"In France, {pct(fr)} of respondents do not avoid AI, against only {pct(eo)} in Western Europe"


def fig_reasons_by_zone(shares: pd.DataFrame) -> plt.Figure:
    """Figure 1: share of each answer, France next to Western Europe (output of reason_shares)."""
    reasons = list(reticences.REASONS)[::-1]  # first reason at the top
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    height = 0.38
    fragile = False
    for offset, zone, colour in [(height / 2, population.FRANCE, HIGHLIGHT),
                                 (-height / 2, population.WESTERN_EUROPE, CONTEXT_DARK)]:
        rows = shares[shares["Zone"] == zone].set_index("reason")
        for i, reason in enumerate(reasons):
            if reason not in rows.index:
                continue
            row = rows.loc[reason]
            hatch = None if row["reliable"] else "///"
            fragile |= not row["reliable"]
            ax.barh(i + offset, row["share"], height=height, color=colour, hatch=hatch, edgecolor="white")
            ax.text(row["share"] + 0.005, i + offset, pct(row["share"]), va="center", fontsize=8.5, color=TEXT)
    ax.set_yticks(range(len(reasons)), [_wrap(r) for r in reasons])
    ax.set_xticks([])
    _title(ax, reasons_title(shares))
    n = shares.groupby("Zone")["n_answered"].first()
    labels = [f"{z} (n = {int(n.get(z, 0)):,})".replace(",", " ") for z in population.ZONES]
    ax.legend(handles=[Patch(color=HIGHLIGHT), Patch(color=CONTEXT_DARK)], labels=labels, frameon=False,
              loc="lower right")
    return _finish(fig, ax, "One answer per respondent: the shares of each zone add up to 100%. "
                            "Denominator: respondents of the zone who answered the question.", fragile)


def share_using_among_avoiding(table: pd.DataFrame) -> tuple[float, int]:
    """Among respondents who give a reason for avoiding AI, share who still use AI tools, and their number."""
    rows = table[table["reason"].isin(reticences.AVOIDING_REASONS)]
    n = int(rows["n_answered"].sum())
    return (rows["n_using"].sum() / n if n else float("nan"), n)


def ai_use_title(table: pd.DataFrame, zone: str) -> str:
    share, n = share_using_among_avoiding(table)
    if n == 0:
        return "Nobody cites a reluctance with these filters"
    if share >= 0.5:
        return f"{pct(share)} of those who cite a reluctance still use AI ({zone})"
    return f"Most of those who cite a reluctance do not use AI: {pct(1 - share)} ({zone})"


def fig_ai_use_by_reason(table: pd.DataFrame, zone: str) -> plt.Figure:
    """Figure 2: for each answer, share who still use AI tools (output of ai_use_by_reason)."""
    data = table.iloc[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    fragile = False
    for i, row in enumerate(data.itertuples()):
        colour = CONTEXT if row.reason == reticences.NOT_AVOIDING_LABEL else HIGHLIGHT
        hatch = None if row.reliable else "///"
        fragile |= not row.reliable
        ax.barh(i, row.share_using, color=colour, hatch=hatch, edgecolor="white", height=0.6)
        ax.text(row.share_using + 0.01, i, f"{pct(row.share_using)}  ({row.n_using}/{row.n_answered})",
                va="center", fontsize=8.5, color=TEXT)
    ax.axvline(0.5, color="#999999", linewidth=0.8, linestyle=":")
    ax.set_yticks(range(len(data)), [_wrap(r) for r in data["reason"]])
    ax.set_xticks([])
    ax.set_xlim(0, 1.15)
    _title(ax, ai_use_title(table, zone))
    return _finish(fig, ax, f"Share of respondents ({zone}) who report using at least one AI tool (question "
                            "AISelect). Denominator: respondents who answered AIAvoid and AISelect.", fragile)


def profile_title(table: pd.DataFrame, reason: str) -> str:
    reliable = table[table["reliable"]]
    if len(reliable) < 2:
        return f"\"{reason}\": too few respondents to compare the groups"
    low, high = reliable.loc[reliable["share"].idxmin()], reliable.loc[reliable["share"].idxmax()]
    return f"\"{reason}\": from {pct(low['share'])} ({low['group']}) to {pct(high['share'])} ({high['group']})"


def fig_reason_by_profile(table: pd.DataFrame, reason: str, dimension: str, zone: str) -> plt.Figure:
    """Figure 3: share giving `reason` in each group of a profile (output of reason_share_by_profile)."""
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    fragile = False
    top = table.loc[table.loc[table["reliable"], "share"].idxmax()]["group"] if table["reliable"].any() else None
    for i, row in enumerate(table.itertuples()):
        colour = HIGHLIGHT if row.group == top else CONTEXT
        hatch = None if row.reliable else "///"
        fragile |= not row.reliable
        ax.bar(i, row.share, color=colour, hatch=hatch, edgecolor="white", width=0.65)
        ax.text(i, row.share + 0.01, f"{pct(row.share)}\nn = {row.n_answered}", ha="center", va="bottom",
                fontsize=8.5, color=TEXT)
    ax.set_xticks(range(len(table)), [_wrap(g, 14) for g in table["group"]])
    ax.set_yticks([])
    ax.set_ylim(0, max(0.1, table["share"].max() * 1.3) if len(table) else 1)
    _title(ax, profile_title(table, reason))
    return _finish(fig, ax, f"{dimension}, respondents ({zone}). Denominator: respondents of the group who answered "
                            "AIAvoid; unknown profile excluded.", fragile)
