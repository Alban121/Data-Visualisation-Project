"""Figures of axis 6 (who chooses French solutions?), built with matplotlib. No Streamlit here.

Same five gestures as the other axes (course rules):
1. a title that states the finding, computed from the data so it stays true when filters change;
2. grey for context, one colour for the message (France);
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

from so_app import choix, population
from so_app.reticences_charts import CONTEXT, CONTEXT_DARK, HIGHLIGHT, TEXT, pct

SOURCE = "Source : Stack Overflow Developer Survey 2026, questions LLMHaveWorkedWith, CloudPlatHaveWorkedWith, " \
         "AICodeAgentHaveWorkedWith."


def _wrap(label: str, width: int = 22) -> str:
    return textwrap.fill(str(label), width)


def _title(ax: plt.Axes, text: str) -> None:
    ax.set_title(textwrap.fill(text, 62), pad=10)


def _finish(fig: plt.Figure, ax: plt.Axes, source_text: str, fragile: bool) -> plt.Figure:
    ax.tick_params(length=0)
    note = f"{SOURCE} {source_text}"
    if fragile:
        note += f" Barres hachurées : moins de {population.MIN_N} répondants, chiffre fragile."
    fig.text(0.01, 0.005, textwrap.fill(note, 120), fontsize=8, color="#777777", ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    return fig


def _denominator(indicator: str) -> str:
    if indicator == choix.ANY_FRENCH:
        return ("« Au moins une solution française » : Mistral AI, OVHcloud, Scaleway ou Mistral Vibe. "
                "Dénominateur : répondants du groupe ayant répondu à au moins une des trois questions.")
    return f"Dénominateur : répondants du groupe ayant répondu à la question où {indicator} est proposé."


def group_title(table: pd.DataFrame, indicator: str) -> str:
    """Title of figure 1, computed from the data: the French group that uses the solution most."""
    fr = table[(table["Zone"] == population.FRANCE) & table["reliable"]]
    what = "une solution française" if indicator == choix.ANY_FRENCH else indicator
    if len(fr) < 2:
        return f"{what} : trop peu de répondants en France pour comparer les groupes"
    top, low = fr.loc[fr["share"].idxmax()], fr.loc[fr["share"].idxmin()]
    if choix.intervals_apart(top, low):
        return (f"En France, {pct(top['share'])} des «\u00a0{top['group']}\u00a0» utilisent {what}, "
                f"contre {pct(low['share'])} des «\u00a0{low['group']}\u00a0»")
    return f"En France, pas d'écart net entre les groupes : de {pct(low['share'])} à {pct(top['share'])} utilisent {what}"


def fig_share_by_group(table: pd.DataFrame, dimension: str, indicator: str) -> plt.Figure:
    """Figure 1: share in each group, France next to Western Europe (output of share_by_group)."""
    groups = [g for g in choix.PROFILE_DIMENSIONS[dimension][1] if g in set(table["group"])][::-1]
    fig, ax = plt.subplots(figsize=(8.5, 1.0 + 0.85 * max(len(groups), 2)))
    height = 0.38
    fragile = False
    for offset, zone, colour in [(height / 2, population.FRANCE, HIGHLIGHT),
                                 (-height / 2, population.WESTERN_EUROPE, CONTEXT_DARK)]:
        rows = table[table["Zone"] == zone].set_index("group")
        for i, group in enumerate(groups):
            if group not in rows.index:
                continue
            row = rows.loc[group]
            hatch = None if row["reliable"] else "///"
            fragile |= not row["reliable"]
            ax.barh(i + offset, row["share"], height=height, color=colour, hatch=hatch, edgecolor="white")
            ax.text(row["share"] + 0.005, i + offset, f"{pct(row['share'])}  (n = {row['n_answered']})",
                    va="center", fontsize=8.5, color=TEXT)
    ax.set_yticks(range(len(groups)), [_wrap(g) for g in groups])
    ax.set_xticks([])
    ax.set_xlim(0, max(0.2, table["share"].max() * 1.35) if len(table) else 1)
    _title(ax, group_title(table, indicator))
    ax.legend(handles=[Patch(color=HIGHLIGHT), Patch(color=CONTEXT_DARK)], labels=list(population.ZONES),
              frameon=False, loc="lower right")
    return _finish(fig, ax, f"Découpage : {dimension.lower()} (profil inconnu exclu). {_denominator(indicator)}",
                   fragile)


def solutions_title(table: pd.DataFrame, zone: str) -> str:
    reliable = table[table["reliable"]]
    if reliable.empty:
        return f"Trop peu de répondants ({zone}) pour comparer les solutions"
    top = reliable.loc[reliable["share"].idxmax()]
    return f"{zone} : la part la plus forte est {top['solution']} chez les «\u00a0{top['group']}\u00a0» ({pct(top['share'])})"


def fig_solutions_by_group(table: pd.DataFrame, dimension: str, zone: str) -> plt.Figure:
    """Figure 2: each solution in each group of one zone (output of solutions_by_group)."""
    groups = [g for g in choix.PROFILE_DIMENSIONS[dimension][1] if g in set(table["group"])]
    solutions = list(choix.SOLUTIONS)
    fig, axes = plt.subplots(1, len(solutions), figsize=(10, 1.0 + 0.6 * max(len(groups), 2)), sharey=True)
    fragile = False
    top = table[table["reliable"]]["share"].max() if table["reliable"].any() else None
    xmax = max(0.15, table["share"].max() * 1.6) if len(table) else 1
    for ax, solution in zip(axes, solutions):
        rows = table[table["solution"] == solution].set_index("group")
        for i, group in enumerate(groups[::-1]):
            if group not in rows.index:
                continue
            row = rows.loc[group]
            colour = HIGHLIGHT if top is not None and row["share"] == top and row["reliable"] else CONTEXT
            hatch = None if row["reliable"] else "///"
            fragile |= not row["reliable"]
            ax.barh(i, row["share"], color=colour, hatch=hatch, edgecolor="white", height=0.6)
            ax.text(row["share"] + 0.005, i, pct(row["share"]), va="center", fontsize=8.5, color=TEXT)
        ax.set_title(solution, fontsize=10, loc="left")
        ax.set_xticks([])
        ax.set_xlim(0, xmax)
        ax.tick_params(length=0)
    axes[0].set_yticks(range(len(groups)), [_wrap(g) for g in groups[::-1]])
    fig.suptitle(textwrap.fill(solutions_title(table, zone), 80), x=0.01, ha="left", fontweight="bold", fontsize=12)
    note = (f"{SOURCE} Répondants ({zone}), découpage : {dimension.lower()}. Chaque solution a son dénominateur : "
            "répondants du groupe ayant répondu à la question où elle est proposée.")
    if fragile:
        note += f" Barres hachurées : moins de {population.MIN_N} répondants, chiffre fragile."
    fig.text(0.01, 0.005, textwrap.fill(note, 130), fontsize=8, color="#777777", ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.1, 1, 0.93))
    return fig
