"""Figures of axis 1 (generative AI: Mistral AI vs the American model vendors), built with matplotlib.

No Streamlit here. Every figure follows the five gestures of the course:
1. a title that states the finding, computed from the data so it stays true when filters change;
2. grey for context, one colour for the message (the highlighted vendor, or France);
3. values written on the figure;
4. no frame, no grid, no useless legend;
5. a source line under the figure: source, population and denominator.
Shares resting on fewer than population.MIN_N respondents are drawn hatched and flagged (decision 0008).

All text shown by this axis is in English (decision 0018). The data keep the shared French zone labels
(population.FRANCE, population.WESTERN_EUROPE); they are translated only for display, with zone_label().
"""

from __future__ import annotations

import textwrap

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch

from so_app import llm, population
from so_app.style import CONTEXT, CONTEXT_DARK, TEXT  # noqa: F401  (shared look, re-exported)

HIGHLIGHT = "#1F4E9E"  # the message: the highlighted vendor, or France
SOURCE = "Source: Stack Overflow Developer Survey 2026, question on LLM model vendors."

# English display labels of the shared (French) zone and experience labels.
ZONE_LABELS = {population.FRANCE: "France", population.WESTERN_EUROPE: "Western Europe"}
EXPERIENCE_LABELS = {
    "0-2 ans": "0-2 years",
    "3-5 ans": "3-5 years",
    "6-10 ans": "6-10 years",
    "11-20 ans": "11-20 years",
    "21 ans et plus": "21 years or more",
}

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
    """English percentage: 12%, 12.3%. Missing values give –."""
    if pd.isna(x):
        return "–"
    return f"{x * 100:.{digits}f}%"


def ratio(x: float, digits: int = 1) -> str:
    """English ratio: 2.5. Missing values give –."""
    if pd.isna(x):
        return "–"
    return f"{x:.{digits}f}"


def zone_label(zone: str) -> str:
    """English name of a zone of population.ZONES."""
    return ZONE_LABELS.get(zone, zone)


def experience_label(band: str) -> str:
    """English name of an experience band of population.EXPERIENCE_LABELS."""
    return EXPERIENCE_LABELS.get(band, band)


def population_caption(who: str, n: int, year: int = 2026) -> str:
    """English population line shown under every figure: who, which year, how many respondents."""
    text = f"Population: {who}, {year} survey, n = {n:,} respondents"
    if not population.is_reliable(n):
        text += f" (fewer than {population.MIN_N} respondents: fragile figure)"
    return text + "."


def _title(ax: plt.Axes, text: str) -> None:
    """Gesture 1: the title states the finding. Wrapped so it is never cut."""
    ax.set_title(textwrap.fill(text, 60), pad=10)


def _finish(fig: plt.Figure, source_text: str, bottom: float = 0.09) -> plt.Figure:
    """Gesture 5: source, population and denominator under the figure."""
    for ax in fig.axes:
        ax.tick_params(length=0)
    fig.tight_layout(rect=(0, bottom, 1, 1))
    fig.text(0.01, 0.005, textwrap.fill(f"{SOURCE} {source_text}", 125), fontsize=8, color="#777777",
             ha="left", va="bottom")
    return fig


def _highlight_label(ax: plt.Axes, vendor: str) -> None:
    for label in ax.get_yticklabels():
        if label.get_text() == vendor:
            label.set_color(HIGHLIGHT)
            label.set_fontweight("bold")


def gap_title(usage: pd.DataFrame, vendor: str) -> str:
    """Title of the France / Western Europe comparison, honest whatever the filters give.

    A ratio is written only when the two 95% intervals do not overlap.
    """
    fr, eo = usage.loc[population.FRANCE], usage.loc[population.WESTERN_EUROPE]
    fr_low, fr_high = llm.wilson_interval(int(fr["n_used"]), int(fr["n_used_answered"]))
    eo_low, eo_high = llm.wilson_interval(int(eo["n_used"]), int(eo["n_used_answered"]))
    if fr_low > eo_high and eo["used_share"] > 0:
        return f"{vendor}: used {ratio(fr['used_share'] / eo['used_share'])} times more in France than in Western Europe"
    if eo_low > fr_high and fr["used_share"] > 0:
        return f"{vendor}: used {ratio(eo['used_share'] / fr['used_share'])} times less in France than in Western Europe"
    if eo_low > fr_high:
        return f"{vendor}: used more in Western Europe than in France"
    return f"{vendor}: no clear gap between France and Western Europe (the intervals overlap)"


# ---------------------------------------------------------------------------
# Figure 1: France vs Western Europe for one vendor
# ---------------------------------------------------------------------------


def fig_france_vs_europe(df: pd.DataFrame, vendor: str = llm.FRENCH_VENDOR) -> plt.Figure:
    """Used and wanted shares of one vendor in France (colour) and Western Europe (grey), with 95% intervals."""
    usage = llm.usage_and_intent(df, vendors=[vendor]).set_index("Zone").reindex(population.ZONES)
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    y, yticks, ylabels, highs = 0.0, [], [], [0.05]
    for measure, label in (("used", "Used last year"), ("wanted", "Wanted next year")):
        for zone, colour in ((population.FRANCE, HIGHLIGHT), (population.WESTERN_EUROPE, CONTEXT_DARK)):
            row = usage.loc[zone]
            k, n = int(row[f"n_{measure}"]), int(row[f"n_{measure}_answered"])
            share = k / n if n else float("nan")
            low, high = llm.wilson_interval(k, n)
            highs.append(high if n else 0.0)
            hatch = None if population.is_reliable(n) else "///"
            ax.barh(y, share, color=colour, height=0.7, hatch=hatch, edgecolor="white")
            if n:
                ax.errorbar(share, y, xerr=[[max(0.0, share - low)], [max(0.0, high - share)]], fmt="none",
                            ecolor=TEXT, capsize=3, lw=1)
                ax.text(high + 0.005, y, f"{pct(share, 1)}  (n = {n})", va="center", color=TEXT, fontsize=9)
            yticks.append(y)
            ylabels.append(f"{label}\n{zone_label(zone)}" if zone == population.FRANCE else zone_label(zone))
            y += 1
        y += 0.6
    ax.set_yticks(yticks, ylabels)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.set_xlim(0, max(highs) * 1.6)
    _title(ax, gap_title(usage, vendor))
    return _finish(fig, "Population: respondents of each zone who answered the question (used / wanted). "
                        "Lines: 95% confidence interval.")


# ---------------------------------------------------------------------------
# Figure 2: the market in one zone, used vs wanted
# ---------------------------------------------------------------------------


def fig_used_vs_wanted(df: pd.DataFrame, zone: str = population.FRANCE, top: int = 7,
                       highlight: str = llm.FRENCH_VENDOR) -> plt.Figure:
    """Dumbbell chart: for each vendor, share who used it (hollow dot) and share who want it (full dot)."""
    usage = llm.usage_and_intent(df)
    usage = usage[(usage["Zone"] == zone) & ~usage["vendor"].str.startswith("Other")]
    chosen = usage.nlargest(top, "used_share")
    if highlight not in chosen["vendor"].values:
        chosen = pd.concat([chosen, usage[usage["vendor"] == highlight]])
    chosen = chosen.sort_values("used_share")

    fig, ax = plt.subplots(figsize=(7.5, 0.42 * len(chosen) + 1.7))
    for i, row in enumerate(chosen.itertuples()):
        is_hl = row.vendor == highlight
        colour = HIGHLIGHT if is_hl else CONTEXT_DARK
        ax.annotate("", xy=(row.wanted_share, i), xytext=(row.used_share, i),
                    arrowprops={"arrowstyle": "-|>", "color": colour if is_hl else CONTEXT, "lw": 1.6})
        ax.scatter(row.used_share, i, s=45, facecolor="white", edgecolor=colour, zorder=3, lw=1.5)
        ax.scatter(row.wanted_share, i, s=45, color=colour, zorder=3)
        ax.text(max(row.used_share, row.wanted_share) + 0.02, i, f"{pct(row.used_share)} → {pct(row.wanted_share)}",
                va="center", fontsize=9, color=colour, fontweight="bold" if is_hl else "normal")
    ax.set_yticks(range(len(chosen)), chosen["vendor"])
    _highlight_label(ax, highlight)
    ax.set_xlim(0, min(1.15, chosen[["used_share", "wanted_share"]].max().max() + 0.25))
    ax.set_xticks([])
    ax.set_xlabel("○ used last year   →   ● wanted next year", fontsize=9, color="#555555")

    n_used = int(usage["n_used_answered"].max()) if len(usage) else 0
    n_wanted = int(usage["n_wanted_answered"].max()) if len(usage) else 0
    row = usage.set_index("vendor").reindex([highlight]).iloc[0]
    if pd.notna(row["used_share"]) and n_used and n_wanted:
        verb = "more" if row["wanted_share"] > row["used_share"] else "less"
        title = (f"{zone_label(zone)}: {highlight} is {verb} wanted ({pct(row['wanted_share'])}) "
                 f"than used ({pct(row['used_share'])})")
    else:
        title = f"{zone_label(zone)}: model vendors used and wanted"
    _title(ax, title)
    return _finish(fig, f"Population: respondents ({zone_label(zone)}) who answered the \"used\" question "
                        f"(n = {n_used}) and the \"wanted\" question (n = {n_wanted}). "
                        "Each share has its own denominator.")


# ---------------------------------------------------------------------------
# Figure 3: loyalty (users who want to keep it) and attraction (non-users who want it)
# ---------------------------------------------------------------------------


def fig_loyalty(df: pd.DataFrame, zone: str = population.FRANCE, highlight: str = llm.FRENCH_VENDOR,
                top: int = 6) -> plt.Figure:
    """Two panels of horizontal bars: retention among users, attraction among non-users."""
    table = llm.loyalty(df)
    table = table[(table["Zone"] == zone) & ~table["vendor"].str.startswith("Other") & (table["n_users"] > 0)]
    keep = table.nlargest(top, "n_users")
    if highlight not in keep["vendor"].values:
        keep = pd.concat([keep, table[table["vendor"] == highlight]])
    keep = keep.sort_values("retention")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 0.45 * len(keep) + 2.0), sharey=True)
    for i, row in enumerate(keep.itertuples()):
        colour = HIGHLIGHT if row.vendor == highlight else CONTEXT
        hatch = None if row.reliable else "///"
        ax1.barh(i, row.retention, color=colour, height=0.65, hatch=hatch, edgecolor="white")
        ax1.text(row.retention + 0.02, i, f"{pct(row.retention)} ({row.n_keep}/{row.n_users})", va="center",
                 fontsize=8.5, color=TEXT)
        ax2.barh(i, row.attraction, color=colour, height=0.65, edgecolor="white")
        ax2.text(row.attraction + 0.02, i, f"{pct(row.attraction)} ({row.n_attracted}/{row.n_non_users})",
                 va="center", fontsize=8.5, color=TEXT)
    ax1.set_yticks(range(len(keep)), keep["vendor"])
    _highlight_label(ax1, highlight)
    for ax, label in ((ax1, "Users who want to keep it"), (ax2, "Non-users who want to try it")):
        ax.set_xlim(0, 1.45)
        ax.set_xticks([])
        ax.set_xlabel(label, fontsize=9, color="#555555")

    rows = keep.set_index("vendor")
    if highlight in rows.index and pd.notna(rows.loc[highlight, "retention"]):
        r = rows.loc[highlight]
        title = (f"{zone_label(zone)}: {pct(r['retention'])} of {highlight} users want to keep it, "
                 f"and {pct(r['attraction'])} of the others want to try it")
    else:
        title = f"{zone_label(zone)}: loyalty and attraction of model vendors"
    fig.suptitle(textwrap.fill(title, 80), x=0.01, ha="left", fontweight="bold", fontsize=12)
    return _finish(fig, f"Population: respondents ({zone_label(zone)}) who answered both questions (used and "
                        f"wanted). Hatched: fewer than {population.MIN_N} users (fragile figure).")


# ---------------------------------------------------------------------------
# Figure 4: alongside the American vendors, not instead of them
# ---------------------------------------------------------------------------


def fig_alongside_us(df: pd.DataFrame, vendor: str = llm.FRENCH_VENDOR) -> plt.Figure:
    """Stacked bar per zone: users of `vendor` who also used an American vendor, other vendors only, or it alone."""
    table = llm.alongside_us_vendors(df, vendor).set_index("Zone")
    parts = [
        ("share_with_us", "also an American model", HIGHLIGHT),
        ("share_other_only", "other, non-American models only", CONTEXT_DARK),
        ("share_alone", f"{vendor} alone", CONTEXT),
    ]
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    for i, zone in enumerate(population.ZONES):
        row = table.loc[zone]
        left = 0.0
        n = int(row["n_users"])
        if not n:
            ax.text(0, i, "no user with these filters", va="center", fontsize=9, color=TEXT)
            continue
        hatch = None if population.is_reliable(n) else "///"
        for column, label, colour in parts:
            share = row[column]
            ax.barh(i, share, left=left, color=colour, height=0.6, hatch=hatch, edgecolor="white")
            if share >= 0.06:
                ax.text(left + share / 2, i, pct(share), ha="center", va="center", fontsize=9,
                        color="white" if colour != CONTEXT else TEXT)
            left += share
        ax.text(1.01, i, f"n = {n}", va="center", fontsize=9, color=TEXT)
    ax.set_yticks(range(len(population.ZONES)), [zone_label(z) for z in population.ZONES])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.12)
    ax.set_xticks([])
    handles = [Patch(color=colour, label=label) for _, label, colour in parts]
    ax.legend(handles=handles, frameon=False, loc="upper left", bbox_to_anchor=(0, 0), ncol=3, fontsize=8.5)

    fr = table.loc[population.FRANCE]
    if fr["n_users"]:
        title = f"France: {pct(fr['share_with_us'])} of {vendor} users also use an American model"
    else:
        title = f"{vendor} users: which other vendors?"
    _title(ax, title)
    return _finish(fig, f"Population: respondents of each zone who used {vendor} last year. "
                        f"American vendors: {', '.join(llm.US_VENDORS)}.", bottom=0.13)
