"""Main dashboard: the message for the DINUM and the figures it rests on. No Streamlit here.

Message (decision 0003, wording adjusted by decision 0015): French solutions are used far more by respondents in
France than in Western Europe, mostly alongside American solutions rather than instead of them.

Every function takes the survey restricted to France and Western Europe (`population.keep_zones`).
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from so_app import cloud, llm, multiselect, population
from so_app.stats import intervals_overlap, wilson_interval
from so_app.style import pct, ratio

# American coding agents of the 2026 answer list (companies headquartered in the United States).
US_CODING_AGENTS = (
    "Amazon Q Developer",
    "Claude Code",
    "Cursor",
    "Devin",
    "Gemini Code Assist",
    "GitHub Copilot",
    "Google Antigravity",
    "Google Jules",
    "OpenAI Codex",
    "Replit Agent",
    "Windsurf",
)


@dataclass(frozen=True)
class Solution:
    """A French solution tracked by the dashboard, with the American alternatives of its family."""

    name: str
    family: str
    column: str
    us_alternatives: tuple[str, ...]
    axis: int


# Same columns and same American lists as the axes (axis 1: llm.US_VENDORS, axis 3: cloud.US_HYPERSCALERS).
SOLUTIONS = (
    Solution("Mistral AI", "Modèles d'IA", "LLMHaveWorkedWith", llm.US_VENDORS, 1),
    Solution("Mistral Vibe", "Agents de code", "AICodeAgentHaveWorkedWith", US_CODING_AGENTS, 2),
    Solution("OVHcloud", "Cloud", "CloudPlatHaveWorkedWith", cloud.US_HYPERSCALERS, 3),
    Solution("Scaleway", "Cloud", "CloudPlatHaveWorkedWith", cloud.US_HYPERSCALERS, 3),
)


@dataclass(frozen=True)
class Axis:
    number: int
    title: str
    finding: str
    page: str


# One line per axis for the navigation block. The finding is the message stated on the axis page.
AXES = (
    Axis(1, "IA générative", "Mistral AI : 2,5 fois plus utilisé en France, mais presque toujours avec un modèle "
         "américain.", "pages/1_IA_generative.py"),
    Axis(2, "Agents de code", "Mistral Vibe : 2,9 fois plus utilisé en France, mais en complément des agents "
         "américains.", "pages/2_Agents_de_code.py"),
    Axis(3, "Cloud", "OVHcloud et Scaleway face à AWS, Azure et Google Cloud : adoption, co-usage et intérêt pour "
         "la suite.", "pages/3_Cloud_FR_vs_US.py"),
    Axis(4, "Microsoft et logiciels libres", "En France, SQL Server est moins cité et PostgreSQL davantage.",
         "pages/4_Microsoft_et_logiciels_libres.py"),
    Axis(5, "Réticences envers l'IA", "En France, on évite davantage l'IA, mais la plupart de ceux qui s'en méfient "
         "l'utilisent quand même.", "pages/5_Reticences_IA.py"),
    Axis(6, "Qui choisit les solutions françaises ?", "L'avance française se retrouve dans tous les profils, et elle "
         "est la plus forte chez ceux qui décident des achats d'outils.",
         "pages/6_Qui_choisit_les_solutions_francaises.py"),
)


def france_vs_europe(df: pd.DataFrame) -> pd.DataFrame:
    """One row per solution: share of respondents who used it in France and in Western Europe.

    Denominator: respondents of the zone who answered the solution's question. A ratio is marked as clear
    only when the two 95% intervals do not overlap.
    """
    rows = []
    for sol in SOLUTIONS:
        row = {"solution": sol.name, "family": sol.family, "axis": sol.axis}
        intervals = {}
        for zone, key in ((population.FRANCE, "fr"), (population.WESTERN_EUROPE, "eo")):
            answered = df[(df["Zone"] == zone) & df[sol.column].notna()]
            n = len(answered)
            k = int(multiselect.has_option(answered[sol.column], sol.name).sum())
            low, high = wilson_interval(k, n)
            intervals[key] = (low, high)
            row.update({f"k_{key}": k, f"n_{key}": n, f"share_{key}": k / n if n else float("nan"),
                        f"low_{key}": low, f"high_{key}": high})
        row["ratio"] = row["share_fr"] / row["share_eo"] if row["share_eo"] else float("nan")
        row["clear_gap"] = not intervals_overlap(intervals["fr"], intervals["eo"])
        rows.append(row)
    return pd.DataFrame(rows)


def alongside_us(df: pd.DataFrame, zone: str = population.FRANCE) -> pd.DataFrame:
    """One row per solution: among its users in `zone`, how many also used an American alternative."""
    rows = []
    for sol in SOLUTIONS:
        part = df[(df["Zone"] == zone) & multiselect.has_option(df[sol.column], sol.name)]
        options = part[sol.column].str.split(multiselect.SEPARATOR)
        with_us = options.apply(lambda opts: any(o.strip() in sol.us_alternatives for o in opts))
        n, k = len(part), int(with_us.sum())
        low, high = wilson_interval(k, n)
        rows.append({"solution": sol.name, "family": sol.family, "axis": sol.axis, "n_users": n, "n_with_us": k,
                     "share_with_us": k / n if n else float("nan"), "low": low, "high": high,
                     "reliable": population.is_reliable(n)})
    return pd.DataFrame(rows)


def message(df: pd.DataFrame) -> str:
    """The dashboard title, built from the data so that it always matches the figures below it."""
    gap = france_vs_europe(df).set_index("solution")
    together = alongside_us(df).set_index("solution")
    mistral, ovh = gap.loc["Mistral AI"], gap.loc["OVHcloud"]
    most = (together["share_with_us"] > 0.5).all()
    tail = ("le plus souvent en complément des solutions américaines" if most
            else "pas toujours en complément des solutions américaines")
    return (f"En France, {ratio(mistral['ratio'])} fois plus de Mistral et {ratio(ovh['ratio'], 0)} fois plus "
            f"d'OVHcloud qu'en Europe de l'Ouest, {tail}")


def summary_lines(df: pd.DataFrame) -> list[str]:
    """Plain-language reading of the two figures, each number with its denominator."""
    gap = france_vs_europe(df).set_index("solution")
    together = alongside_us(df).set_index("solution")
    lines = []
    for name in ("Mistral AI", "OVHcloud"):
        g, t = gap.loc[name], together.loc[name]
        lines.append(
            f"**{name}** : {pct(g['share_fr'], 1)} des répondants en France (n = {g['n_fr']}) contre "
            f"{pct(g['share_eo'], 1)} en Europe de l'Ouest (n = {g['n_eo']}) ; {pct(t['share_with_us'])} de ses "
            f"utilisateurs français utilisent aussi une solution américaine ({t['n_with_us']} sur {t['n_users']})."
        )
    return lines


def distinct_respondents(df: pd.DataFrame) -> dict[str, int]:
    """Distinct respondents behind each figure, so the population caption never double-counts a person.

    - answered_fr / answered_eo: respondents of the zone who answered at least one of the three questions;
    - users_fr: respondents in France who used at least one of the four French solutions.
    """
    columns = sorted({sol.column for sol in SOLUTIONS})
    answered = df[columns].notna().any(axis=1)
    used = pd.Series(False, index=df.index)
    for sol in SOLUTIONS:
        used |= multiselect.has_option(df[sol.column], sol.name)
    in_fr, in_eo = df["Zone"] == population.FRANCE, df["Zone"] == population.WESTERN_EUROPE
    return {"answered_fr": int((answered & in_fr).sum()), "answered_eo": int((answered & in_eo).sum()),
            "users_fr": int((used & in_fr).sum())}
