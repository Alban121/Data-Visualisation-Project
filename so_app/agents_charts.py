"""Figures of axis 2 (coding agents), built with matplotlib. No Streamlit here.

Every figure follows the five gestures of the course:
1. a title that states the finding, computed from the data so it stays true when filters change;
2. grey for context, one colour for the message (Mistral Vibe or France);
3. values written on the figure;
4. no frame, no grid, no useless legend;
5. a source line under the figure: source, population and denominator.
Shares resting on fewer than population.MIN_N respondents are drawn hatched and flagged.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # no screen needed (server, tests)

import textwrap

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

from so_app import agents, population

HIGHLIGHT = "#D9480F"  # the message: Mistral Vibe, or France
CONTEXT = "#BDBDBD"  # everything else
CONTEXT_DARK = "#6E6E6E"  # Western Europe when compared with France
TEXT = "#333333"
SOURCE = "Source : Stack Overflow Developer Survey 2026."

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


def pct(x: float, digits: int = 0) -> str:
    """French percentage: 12 %, 12,3 %."""
    if pd.isna(x):
        return "–"
    return f"{x * 100:.{digits}f}".replace(".", ",") + " %"


def _source(fig: plt.Figure, text: str) -> None:
    """Gesture 5: source, population and denominator under the figure."""
    fig.text(0.01, 0.005, textwrap.fill(f"{SOURCE} {text}", 120), fontsize=8, color="#777777", ha="left", va="bottom")


def _title(ax: plt.Axes, text: str) -> None:
    """Gesture 1: the title states the finding. Wrapped so it is never cut."""
    ax.set_title(textwrap.fill(text, 55), pad=10)


def _finish(fig: plt.Figure, source_text: str) -> plt.Figure:
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    _source(fig, source_text)
    return fig


def gap_title(usage: pd.DataFrame, agent: str) -> str:
    """Title of the France / Western Europe comparison, honest whatever the filters give.

    A ratio is stated only when the two 95% intervals do not overlap; otherwise the title says
    there is no clear gap.
    """
    fr, eo = usage.loc[population.FRANCE], usage.loc[population.WESTERN_EUROPE]
    fr_low, fr_high = agents.wilson_interval(int(fr["n_used"]), int(fr["n_used_answered"]))
    eo_low, eo_high = agents.wilson_interval(int(eo["n_used"]), int(eo["n_used_answered"]))
    if fr_low > eo_high and eo["used_share"] > 0:
        ratio = str(round(fr["used_share"] / eo["used_share"], 1)).replace(".", ",")
        return f"{agent} : {ratio} fois plus utilisé en France qu'en Europe de l'Ouest"
    if eo_low > fr_high and fr["used_share"] > 0:
        ratio = str(round(eo["used_share"] / fr["used_share"], 1)).replace(".", ",")
        return f"{agent} : {ratio} fois moins utilisé en France qu'en Europe de l'Ouest"
    if eo_low > fr_high:
        return f"{agent} : plus utilisé en Europe de l'Ouest qu'en France"
    return f"{agent} : pas d'écart net entre la France et l'Europe de l'Ouest (intervalles qui se chevauchent)"


# ---------------------------------------------------------------------------
# Figure 1: France vs Western Europe for Mistral Vibe
# ---------------------------------------------------------------------------


def fig_france_vs_europe(df: pd.DataFrame, agent: str = agents.FRENCH_AGENT) -> plt.Figure:
    """Used and wanted shares of one agent in France (colour) and Western Europe (grey), with 95% intervals."""
    usage = agents.usage_and_intent(df, agents=[agent]).set_index("Zone").reindex(population.ZONES)
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    measures = [("used", "Utilisé l'an dernier"), ("wanted", "Voulu pour les 6 prochains mois")]
    y = 0
    yticks, ylabels, highs = [], [], [0.05]
    for measure, label in measures:
        for zone, colour in ((population.FRANCE, HIGHLIGHT), (population.WESTERN_EUROPE, CONTEXT_DARK)):
            row = usage.loc[zone]
            k, n = int(row[f"n_{measure}"]), int(row[f"n_{measure}_answered"])
            share = k / n if n else float("nan")
            low, high = agents.wilson_interval(k, n)
            highs.append(high if n else 0.0)
            reliable = population.is_reliable(n)
            ax.barh(y, share, color=colour, height=0.7, hatch=None if reliable else "///", edgecolor="white")
            if n:
                ax.errorbar(share, y, xerr=[[max(0.0, share - low)], [max(0.0, high - share)]], fmt="none", ecolor=TEXT, capsize=3, lw=1)
                ax.text(high + 0.005, y, f"{pct(share, 1)}  (n = {n})", va="center", color=TEXT, fontsize=9)
            yticks.append(y)
            ylabels.append(f"{label}\n{zone}" if zone == population.FRANCE else zone)
            y += 1
        y += 0.6
    ax.set_yticks(yticks, ylabels)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.set_xlim(0, max(highs) * 1.6)  # room for the interval and its label

    _title(ax, gap_title(usage, agent))
    return _finish(
        fig,
        "Population : répondants de chaque zone ayant répondu à la question sur les agents de code "
        "(utilisés / voulus). Traits : intervalle de confiance à 95 %.",
    )


# ---------------------------------------------------------------------------
# Figure 2: the market, used vs wanted, for each agent
# ---------------------------------------------------------------------------


def fig_used_vs_wanted(df: pd.DataFrame, zone: str = population.FRANCE, top: int = 8,
                       highlight: str = agents.FRENCH_AGENT) -> plt.Figure:
    """Dumbbell chart: for each agent, share who used it (hollow dot) and share who want it (full dot)."""
    usage = agents.usage_and_intent(df)
    usage = usage[usage["Zone"] == zone]
    chosen = usage.nlargest(top, "used_share")
    if highlight not in chosen["agent"].values:
        chosen = pd.concat([chosen, usage[usage["agent"] == highlight]])
    chosen = chosen.sort_values("used_share")

    fig, ax = plt.subplots(figsize=(7.5, 0.42 * len(chosen) + 1.6))
    for i, row in enumerate(chosen.itertuples()):
        colour = HIGHLIGHT if row.agent == highlight else CONTEXT_DARK
        ax.annotate("", xy=(row.wanted_share, i), xytext=(row.used_share, i),
                    arrowprops={"arrowstyle": "-|>", "color": colour if row.agent == highlight else CONTEXT, "lw": 1.6})
        ax.scatter(row.used_share, i, s=45, facecolor="white", edgecolor=colour, zorder=3, lw=1.5)
        ax.scatter(row.wanted_share, i, s=45, color=colour, zorder=3)
        right = max(row.used_share, row.wanted_share)
        ax.text(right + 0.02, i, f"{pct(row.used_share)} → {pct(row.wanted_share)}", va="center",
                fontsize=9, color=colour, fontweight="bold" if row.agent == highlight else "normal")
    ax.set_yticks(range(len(chosen)), chosen["agent"])
    for label in ax.get_yticklabels():
        if label.get_text() == highlight:
            label.set_color(HIGHLIGHT)
            label.set_fontweight("bold")
    ax.set_xlim(0, min(1, chosen[["used_share", "wanted_share"]].max().max() + 0.22))
    ax.set_xticks([])
    ax.set_xlabel("○ utilisé l'an dernier   →   ● voulu pour les 6 prochains mois", fontsize=9, color="#555555")

    n_used = int(usage["n_used_answered"].max()) if len(usage) else 0
    n_wanted = int(usage["n_wanted_answered"].max()) if len(usage) else 0
    row = usage.set_index("agent").reindex([highlight]).iloc[0]
    if pd.notna(row["used_share"]):
        verb = "plus" if row["wanted_share"] > row["used_share"] else "moins"
        title = (f"{zone} : {highlight} est {verb} voulu ({pct(row['wanted_share'])}) "
                 f"qu'utilisé ({pct(row['used_share'])})")
    else:
        title = f"{zone} : agents de code utilisés et voulus"
    _title(ax, title)
    return _finish(
        fig,
        f"Population : répondants ({zone}) ayant répondu à la question « utilisé » (n = {n_used}) "
        f"et « voulu » (n = {n_wanted}). Chaque part est calculée sur son propre dénominateur.",
    )


# ---------------------------------------------------------------------------
# Figure 3: loyalty
# ---------------------------------------------------------------------------


def fig_retention(df: pd.DataFrame, zone: str = population.FRANCE, highlight: str = agents.FRENCH_AGENT,
                  min_users: int = 10, top: int = 9) -> plt.Figure:
    """Horizontal bars: among users of each agent, share who want to keep it. n written on each bar."""
    table = agents.retention(df)
    table = table[(table["Zone"] == zone) & (table["n_users"] >= min_users)]
    # Keep the most used agents, always including the highlighted one.
    keep = table.nlargest(top, "n_users")
    if highlight not in keep["agent"].values:
        keep = pd.concat([keep, table[table["agent"] == highlight]])
    keep = keep.sort_values("retention")

    fig, ax = plt.subplots(figsize=(7.5, 0.42 * len(keep) + 1.6))
    for i, row in enumerate(keep.itertuples()):
        colour = HIGHLIGHT if row.agent == highlight else CONTEXT
        ax.barh(i, row.retention, color=colour, height=0.65, hatch=None if row.reliable else "///",
                edgecolor="white")
        note = "" if row.reliable else " – fragile"
        ax.text(row.retention + 0.01, i, f"{pct(row.retention)}  ({row.n_keep}/{row.n_users}){note}",
                va="center", fontsize=9, color=TEXT)
    ax.set_yticks(range(len(keep)), keep["agent"])
    for label in ax.get_yticklabels():
        if label.get_text() == highlight:
            label.set_color(HIGHLIGHT)
            label.set_fontweight("bold")
    ax.set_xlim(0, 1.25)
    ax.set_xticks([])

    rows = keep.set_index("agent")
    reference = "GitHub Copilot" if highlight != "GitHub Copilot" else "Claude Code"
    if highlight in rows.index and reference in rows.index:
        title = (f"{zone} : {pct(rows.loc[highlight, 'retention'])} des utilisateurs veulent garder {highlight}, "
                 f"contre {pct(rows.loc[reference, 'retention'])} pour {reference}")
    else:
        title = f"{zone} : part des utilisateurs qui veulent garder leur agent"
    _title(ax, title)
    return _finish(
        fig,
        f"Population : répondants ({zone}) ayant utilisé l'agent et répondu à la question « voulu ». "
        f"Agents d'au moins {min_users} utilisateurs. Hachuré : moins de {population.MIN_N} utilisateurs.",
    )


# ---------------------------------------------------------------------------
# Figure 4: Mistral Vibe users combine several agents
# ---------------------------------------------------------------------------


def fig_agents_per_user(df: pd.DataFrame, zone: str = population.FRANCE, agent: str = agents.FRENCH_AGENT) -> plt.Figure:
    """Grouped bars on a common scale: how many agents users of `agent` use, compared with other users."""
    table, counts = agents.agents_count_distribution(df, agent=agent, zone=zone)
    groups = [f"Utilisateurs de {agent}", "Autres utilisateurs d'agents"]
    table = table.reindex(columns=groups).fillna(0.0)
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    width = 0.38
    x = range(len(table))
    for offset, group, colour in ((-width / 2, groups[0], HIGHLIGHT), (width / 2, groups[1], CONTEXT)):
        values = table[group]
        n = int(counts.get(group, 0))
        hatch = None if population.is_reliable(n) else "///"
        ax.bar([i + offset for i in x], values, width=width, color=colour, hatch=hatch, edgecolor="white",
               label=f"{group} (n = {n})")
        for i, v in zip(x, values):
            ax.text(i + offset, v + 0.008, pct(v), ha="center", fontsize=8.5, color=TEXT)
    labels = {"1": "1 agent", "5 et plus": "5 agents ou plus"}
    ax.set_xticks(list(x), [labels.get(i, f"{i} agents") for i in table.index])
    ax.spines["bottom"].set_visible(True)
    ax.set_yticks([])
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    single_agent = table.loc["1"] if "1" in table.index else pd.Series({g: float("nan") for g in groups})
    _title(ax, f"{zone} : {pct(single_agent[groups[0]])} des utilisateurs de {agent} n'utilisent que lui, "
                 f"contre {pct(single_agent[groups[1]])} pour les autres")
    return _finish(
        fig,
        f"Population : répondants ({zone}) ayant déclaré au moins un agent de code utilisé l'an dernier. "
        "Part de chaque groupe selon le nombre d'agents utilisés.",
    )


# ---------------------------------------------------------------------------
# Figure 5: the gap holds in every segment
# ---------------------------------------------------------------------------


def fig_share_by_segment(df: pd.DataFrame, segment: str = "ExperienceBand", agent: str = agents.FRENCH_AGENT) -> plt.Figure:
    """Dot plot: share of agent users who used `agent`, France vs Western Europe, in each segment."""
    table = agents.share_by_segment(df, segment, agent=agent)
    order = list(dict.fromkeys(table.sort_values("segment")["segment"]))
    if segment == "ExperienceBand":
        order = [b for b in population.EXPERIENCE_LABELS if b in order]
    elif segment == "OrgSizeGroup":
        order = [b for b in agents.ORG_SIZE_ORDER if b in order]
    fig, ax = plt.subplots(figsize=(7.5, 0.5 * len(order) + 1.7))
    for zone, colour, dy in ((population.FRANCE, HIGHLIGHT, -0.12), (population.WESTERN_EUROPE, CONTEXT_DARK, 0.12)):
        part = table[table["Zone"] == zone].set_index("segment").reindex(order)
        for i, seg in enumerate(order):
            row = part.loc[seg]
            if pd.isna(row["share"]):
                continue
            reliable = bool(row["reliable"])
            ax.scatter(row["share"], i + dy, s=55, color=colour if reliable else "white", edgecolor=colour,
                       lw=1.5, zorder=3)
            ax.text(row["share"] + 0.006, i + dy, f"{pct(row['share'])} (n = {int(row['n_answered'])})",
                    va="center", fontsize=8.5, color=colour)
    ax.set_yticks(range(len(order)), order)
    ax.invert_yaxis()
    ax.set_xlim(0, max(table["share"].max() * 1.6, 0.05))
    ax.set_xticks([])
    handles = [
        Line2D([], [], marker="o", ls="", color=HIGHLIGHT, label="France"),
        Line2D([], [], marker="o", ls="", color=CONTEXT_DARK, label="Europe de l'Ouest"),
        Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=CONTEXT_DARK,
               label=f"moins de {population.MIN_N} répondants (fragile)"),
    ]
    ax.legend(handles=handles, frameon=False, loc="upper left", bbox_to_anchor=(0, 0), ncol=3, fontsize=8.5)
    label = agents.SEGMENTS.get(segment, segment).lower()

    fr = table[(table["Zone"] == population.FRANCE) & table["reliable"]].set_index("segment")["share"]
    eo = table[(table["Zone"] == population.WESTERN_EUROPE)].set_index("segment")["share"]
    common = fr.index.intersection(eo.index)
    if len(common) and (fr[common] > eo[common]).all():
        title = f"{agent} est plus utilisé en France dans chaque groupe ({label})"
    else:
        title = f"{agent} selon le groupe ({label}) : France et Europe de l'Ouest"
    _title(ax, title)
    return _finish(
        fig,
        f"Population : répondants de chaque zone et de chaque groupe ayant répondu à la question sur les agents "
        f"utilisés (n sous chaque point). Part qui a utilisé {agent} l'an dernier.",
    )
