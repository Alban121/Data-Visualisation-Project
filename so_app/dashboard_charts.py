"""Figures of the main dashboard, built with matplotlib. No Streamlit here.

Same five gestures as the axes: a title that states the finding (computed from the data), one colour for
France and greys for the context, values written on the figure, no clutter, a source line under it.
"""

from __future__ import annotations

import textwrap

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

from so_app import dashboard, population
from so_app.style import CONTEXT, CONTEXT_DARK, HIGHLIGHT, SOURCE, TEXT, pct, ratio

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
    }
)


def _title(ax: plt.Axes, text: str) -> None:
    ax.set_title(textwrap.fill(text, 60), pad=10)


def _finish(fig: plt.Figure, text: str) -> plt.Figure:
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.text(0.01, 0.005, textwrap.fill(f"{SOURCE} {text}", 125), fontsize=8, color="#777777", ha="left",
             va="bottom")
    return fig


def _labels(table: pd.DataFrame) -> list[str]:
    return [f"{row.solution}\n{row.family}" for row in table.itertuples()]


def fig_france_vs_europe(df: pd.DataFrame) -> plt.Figure:
    """For each French solution: share of respondents who used it, France (colour) vs Western Europe (grey)."""
    table = dashboard.france_vs_europe(df)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    height = 0.36
    for i, row in enumerate(table.itertuples()):
        for zone_key, colour, dy in (("fr", HIGHLIGHT, -height / 2), ("eo", CONTEXT_DARK, height / 2)):
            share, low, high, n = (getattr(row, f"share_{zone_key}"), getattr(row, f"low_{zone_key}"),
                                   getattr(row, f"high_{zone_key}"), getattr(row, f"n_{zone_key}"))
            ax.barh(i + dy, share, height=height * 0.92, color=colour,
                    hatch=None if population.is_reliable(n) else "///", edgecolor="white")
            ax.errorbar(share, i + dy, xerr=[[max(0.0, share - low)], [max(0.0, high - share)]], fmt="none",
                        ecolor=TEXT, capsize=2.5, lw=0.9)
            ax.text(high + 0.006, i + dy, pct(share, 1), va="center", fontsize=8.5, color=colour)
        note = f"× {ratio(row.ratio)}" if row.clear_gap else "pas d'écart net"
        ax.text(table[["high_fr", "high_eo"]].max().max() + 0.075, i, note, va="center", fontsize=10,
                fontweight="bold", color=HIGHLIGHT if row.clear_gap else CONTEXT_DARK)
    ax.set_yticks(range(len(table)), _labels(table))
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.set_xlim(0, table[["high_fr", "high_eo"]].max().max() + 0.13)
    handles = [Line2D([], [], marker="s", ls="", color=HIGHLIGHT, label="France"),
               Line2D([], [], marker="s", ls="", color=CONTEXT_DARK, label="Europe de l'Ouest")]
    ax.legend(handles=handles, frameon=False, loc="upper left", bbox_to_anchor=(0, 0), ncol=2, fontsize=8.5)

    clear = table[table["clear_gap"]]
    if len(clear) == len(table):
        title = (f"Les {len(table)} solutions françaises suivies sont {ratio(clear['ratio'].min())} à "
                 f"{ratio(clear['ratio'].max(), 0)} fois plus utilisées en France qu'en Europe de l'Ouest")
    else:
        title = "Utilisation des solutions françaises en France et en Europe de l'Ouest"
    _title(ax, title)
    n_text = ", ".join(f"{r.solution} {r.n_fr} / {r.n_eo}" for r in table.drop_duplicates("family").itertuples())
    return _finish(fig, "Population : répondants de chaque zone ayant répondu à la question de la famille "
                        f"(n France / Europe de l'Ouest : {n_text}). Traits : intervalle de confiance à 95 %. "
                        "« × » : rapport France / Europe, écrit seulement si les intervalles ne se chevauchent pas.")


def fig_alongside_us(df: pd.DataFrame, zone: str = population.FRANCE) -> plt.Figure:
    """For each French solution: among its users, share who also used an American alternative."""
    table = dashboard.alongside_us(df, zone)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for i, row in enumerate(table.itertuples()):
        ax.barh(i, 1, color="#EFEFEF", height=0.6)  # 100 % track: what is left is "French solution only"
        ax.barh(i, row.share_with_us, color=CONTEXT_DARK, height=0.6,
                hatch=None if row.reliable else "///", edgecolor="white")
        ax.text(row.share_with_us - 0.01, i, pct(row.share_with_us), va="center", ha="right", color="white",
                fontsize=9.5, fontweight="bold")
        ax.text(1.01, i, f"{row.n_with_us} sur {row.n_users}" + ("" if row.reliable else " (fragile)"),
                va="center", fontsize=8.5, color=TEXT)
    ax.set_yticks(range(len(table)), _labels(table))
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.set_xlim(0, 1.2)

    rows = table.set_index("solution")
    high, low = rows["share_with_us"].idxmax(), rows["share_with_us"].idxmin()
    _title(ax, f"{zone} : {pct(rows.loc[high, 'share_with_us'])} des utilisateurs de {high} utilisent aussi une "
               f"solution américaine, {pct(rows.loc[low, 'share_with_us'])} pour {low}")
    return _finish(fig, f"Population : utilisateurs de chaque solution ({zone}). Barre grise : utilisent aussi au "
                        "moins une solution américaine de la même famille (listes dans la décision 0015). "
                        "Partie claire : aucune solution américaine de la famille.")
