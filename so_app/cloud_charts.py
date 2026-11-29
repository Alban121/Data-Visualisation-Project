"""Figures of axis 3 (Cloud platforms: OVHcloud & Scaleway vs US hyperscalers), built with matplotlib."""

from __future__ import annotations

import textwrap

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch

from so_app import cloud, population

HIGHLIGHT = "#D9480F"  # France / French cloud
CONTEXT = "#BDBDBD"  # Secondary / other platforms
CONTEXT_DARK = "#6E6E6E"  # Western Europe / Current non-FR
TEXT = "#333333"
SOURCE = "Source: Stack Overflow Developer Survey 2026, questions CloudPlatHaveWorkedWith / CloudPlatWantToWorkWith."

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


def pct(x: float, digits: int = 1) -> str:
    """English percentage: 19.8%."""
    if pd.isna(x):
        return "–"
    return f"{x * 100:.{digits}f}%"


def _wrap(label: str, width: int = 24) -> str:
    return textwrap.fill(str(label), width)


def _title(ax: plt.Axes, text: str) -> None:
    ax.set_title(textwrap.fill(text, 66), pad=12)


def _finish(fig: plt.Figure, ax: plt.Axes, source_text: str, fragile: bool) -> plt.Figure:
    ax.tick_params(length=0)
    note = f"{SOURCE} {source_text}"
    if fragile:
        note += f" Hatched bars: fewer than {population.MIN_N} respondents (fragile estimate)."
    fig.text(0.01, 0.005, textwrap.fill(note, 120), fontsize=8, color="#777777", ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    return fig


def title_platforms_by_zone(shares: pd.DataFrame) -> str:
    """Dynamic finding title for Figure 1."""
    ovh = shares[shares["platform"] == "OVHcloud"].set_index("Zone")
    if not {population.FRANCE, population.WESTERN_EUROPE} <= set(ovh.index):
        return "Cloud platform adoption in France and Western Europe"
    fr, eo = ovh.loc[population.FRANCE, "share"], ovh.loc[population.WESTERN_EUROPE, "share"]
    if not cloud.gap_is_clear(shares, "OVHcloud"):
        return f"OVHcloud: {pct(fr)} in France vs {pct(eo)} in Western Europe (no significant gap with current filters)"
    ratio = (fr / eo) if eo > 0 else 0
    if ratio >= 2:
        return f"In France, OVHcloud is used {ratio:.1f}x more than in Western Europe ({pct(fr)} vs {pct(eo)})"
    return f"OVHcloud reaches {pct(fr)} in France, compared to {pct(eo)} in Western Europe"


def fig_platforms_by_zone(shares: pd.DataFrame) -> plt.Figure:
    """Figure 1: Cloud platforms usage share, France vs Western Europe."""
    ordered = list(cloud.DEFAULT_PLATFORMS)[::-1]
    labels_y = [cloud.SHORT_LABELS.get(p, p) for p in ordered]

    fig, ax = plt.subplots(figsize=(8.8, 5.0))
    height = 0.38
    fragile = False
    max_val = 0.0

    for offset, zone, colour in [
        (height / 2, population.FRANCE, HIGHLIGHT),
        (-height / 2, population.WESTERN_EUROPE, CONTEXT_DARK),
    ]:
        rows = shares[shares["Zone"] == zone].set_index("platform")
        for i, plat in enumerate(ordered):
            if plat not in rows.index:
                continue
            row = rows.loc[plat]
            val = float(row["share"]) if pd.notna(row["share"]) else 0.0
            max_val = max(max_val, val)
            hatch = None if row["reliable"] else "///"
            fragile |= not row["reliable"]
            ax.barh(i + offset, val, height=height, color=colour, hatch=hatch, edgecolor="white")
            ax.text(val + 0.006, i + offset, pct(row["share"]), va="center", fontsize=8.5, color=TEXT)

    ax.set_yticks(range(len(ordered)), [_wrap(lbl) for lbl in labels_y])
    ax.set_xticks([])
    ax.set_xlim(0, max(0.25, max_val * 1.18))
    _title(ax, title_platforms_by_zone(shares))

    n = shares.groupby("Zone")["n_answered"].first()
    legend_labels = [
        f"{cloud.ZONE_LABELS_EN.get(z, z)} (n = {int(n.get(z, 0)):,})" for z in population.ZONES
    ]
    ax.legend(
        handles=[Patch(color=HIGHLIGHT), Patch(color=CONTEXT_DARK)],
        labels=legend_labels,
        frameon=False,
        loc="lower right",
    )
    return _finish(
        fig,
        ax,
        "Multiple-choice question: shares exceed 100%. Denominator: respondents in each zone who answered CloudPlatHaveWorkedWith.",
        fragile,
    )


def fig_cooccurrence(cooc: pd.DataFrame) -> plt.Figure:
    """Figure 2: Among French cloud users (OVHcloud/Scaleway), share also using AWS/Azure/GCP."""
    fr_row = cooc[cooc["Zone"] == population.FRANCE]
    fig, ax = plt.subplots(figsize=(8.8, 3.0))
    fragile = False

    if fr_row.empty or fr_row.iloc[0]["n_french_cloud"] == 0:
        ax.text(0.5, 0.5, "No OVHcloud or Scaleway users match the current filters.", ha="center", va="center")
        ax.set_xticks([])
        ax.set_yticks([])
        return _finish(fig, ax, "Sub-population: respondents in France using OVHcloud or Scaleway.", False)

    row = fr_row.iloc[0]
    fragile = not bool(row["reliable"])
    hatch = None if row["reliable"] else "///"

    categories = [
        "French cloud only\n(OVHcloud / Scaleway)",
        "French cloud + US hyperscaler\n(AWS, Azure, or Google Cloud)",
    ]
    values = [float(row["share_only_french"]), float(row["share_with_us"])]
    counts = [int(row["n_only_french"]), int(row["n_with_us"])]
    colours = [CONTEXT, HIGHLIGHT]

    for i, (val, cnt, col) in enumerate(zip(values, counts, colours)):
        ax.barh(i, val, height=0.55, color=col, hatch=hatch, edgecolor="white")
        ax.text(
            val + 0.012,
            i,
            f"{pct(val, 0)}  ({cnt}/{int(row['n_french_cloud'])})",
            va="center",
            fontsize=9.5,
            color=TEXT,
        )

    ax.set_yticks(range(len(categories)), categories)
    ax.set_xticks([])
    ax.set_xlim(0, 1.18)
    _title(
        ax,
        f"In France, {pct(row['share_with_us'], 0)} of OVHcloud or Scaleway users also rely on a US hyperscaler",
    )
    return _finish(
        fig,
        ax,
        f"Sub-population: respondents in France using OVHcloud or Scaleway (n = {int(row['n_french_cloud'])}).",
        fragile,
    )


def fig_have_vs_want(merged: pd.DataFrame, zone: str) -> plt.Figure:
    """Figure 3: Current usage (HaveWorkedWith) vs Desired next year (WantToWorkWith) in selected zone."""
    ordered = list(cloud.DEFAULT_PLATFORMS)[::-1]
    sub = merged[merged["Zone"] == zone].set_index("platform")
    zone_en = cloud.ZONE_LABELS_EN.get(zone, zone)

    fig, ax = plt.subplots(figsize=(8.8, 5.0))
    height = 0.38
    fragile = False
    max_val = 0.0

    for i, plat in enumerate(ordered):
        if plat not in sub.index:
            continue
        row = sub.loc[plat]
        v_have = float(row["share_have"]) if pd.notna(row["share_have"]) else 0.0
        v_want = float(row["share_want"]) if pd.notna(row["share_want"]) else 0.0
        max_val = max(max_val, v_have, v_want)

        rel_have = bool(row["reliable_have"]) if pd.notna(row["reliable_have"]) else False
        rel_want = bool(row["reliable_want"]) if pd.notna(row["reliable_want"]) else False
        fragile |= (not rel_have) or (not rel_want)

        col_have = HIGHLIGHT if plat in cloud.FRENCH_CLOUDS else CONTEXT_DARK
        col_want = "#F59F00" if plat in cloud.FRENCH_CLOUDS else CONTEXT

        ax.barh(i + height / 2, v_have, height=height, color=col_have, hatch=None if rel_have else "///", edgecolor="white")
        ax.text(v_have + 0.006, i + height / 2, pct(row["share_have"]), va="center", fontsize=8.5, color=TEXT)

        ax.barh(i - height / 2, v_want, height=height, color=col_want, hatch=None if rel_want else "///", edgecolor="white")
        ax.text(v_want + 0.006, i - height / 2, pct(row["share_want"]), va="center", fontsize=8.5, color=TEXT)

    labels_y = [cloud.SHORT_LABELS.get(p, p) for p in ordered]
    ax.set_yticks(range(len(ordered)), [_wrap(lbl) for lbl in labels_y])
    ax.set_xticks([])
    ax.set_xlim(0, max(0.25, max_val * 1.18))

    ovh_row = sub.loc["OVHcloud"] if "OVHcloud" in sub.index else None
    if ovh_row is not None and pd.notna(ovh_row["share_have"]) and pd.notna(ovh_row["share_want"]):
        title = (
            f"OVHcloud ({zone_en}): {pct(ovh_row['share_have'])} currently use it, "
            f"{pct(ovh_row['share_want'])} want to work with it next year"
        )
    else:
        title = f"Current usage vs next-year intention ({zone_en})"
    _title(ax, title)

    n_have = int(sub["n_answered_have"].dropna().iloc[0]) if not sub["n_answered_have"].dropna().empty else 0
    n_want = int(sub["n_answered_want"].dropna().iloc[0]) if not sub["n_answered_want"].dropna().empty else 0
    ax.legend(
        handles=[Patch(color=HIGHLIGHT), Patch(color="#F59F00"), Patch(color=CONTEXT_DARK), Patch(color=CONTEXT)],
        labels=[
            f"Current · French cloud (n = {n_have})",
            f"Desired · French cloud (n = {n_want})",
            f"Current · Other (n = {n_have})",
            f"Desired · Other (n = {n_want})",
        ],
        frameon=False,
        loc="lower right",
        fontsize=8.5,
    )
    return _finish(
        fig,
        ax,
        f"Respondents ({zone_en}) who answered CloudPlatHaveWorkedWith (n = {n_have}) and CloudPlatWantToWorkWith (n = {n_want}).",
        fragile,
    )


def fig_french_cloud_by_profile(table: pd.DataFrame, dimension: str, zone: str) -> plt.Figure:
    """Figure 4: Share using OVHcloud or Scaleway across groups of a profile dimension."""
    zone_en = cloud.ZONE_LABELS_EN.get(zone, zone)
    fig, ax = plt.subplots(figsize=(8.8, 4.4))
    fragile = False
    reliable = table[table["reliable"]]
    top = reliable.loc[reliable["share"].idxmax(), "group"] if not reliable.empty else None

    for i, row in enumerate(table.itertuples()):
        colour = HIGHLIGHT if row.group == top else CONTEXT
        hatch = None if row.reliable else "///"
        fragile |= not row.reliable
        ax.bar(i, row.share, color=colour, hatch=hatch, edgecolor="white", width=0.6)
        ax.text(
            i,
            row.share + 0.008,
            f"{pct(row.share)}\nn = {row.n_answered}",
            ha="center",
            va="bottom",
            fontsize=8.5,
            color=TEXT,
        )

    ax.set_xticks(range(len(table)), [_wrap(g, 16) for g in table["group"]])
    ax.set_yticks([])
    ax.set_ylim(0, max(0.15, table["share"].max() * 1.32) if len(table) else 1)

    if len(reliable) >= 2:
        low, high = reliable.loc[reliable["share"].idxmin()], reliable.loc[reliable["share"].idxmax()]
        title = (
            f"OVHcloud or Scaleway adoption ({zone_en}) by {dimension.lower()}: "
            f"from {pct(low['share'])} ({low['group']}) to {pct(high['share'])} ({high['group']})"
        )
    else:
        title = f"OVHcloud or Scaleway adoption ({zone_en}) by {dimension.lower()}"
    _title(ax, title)

    return _finish(
        fig,
        ax,
        f"Share of respondents ({zone_en}) using OVHcloud or Scaleway. Denominator: group respondents who answered CloudPlatHaveWorkedWith.",
        fragile,
    )