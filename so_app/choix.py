"""Axis 6: who chooses French solutions? Organisation size, role in tool purchases, sector.

A "French solution" is one of the four tools followed by the project (decision 0004):
Mistral AI (`LLMHaveWorkedWith`), OVHcloud and Scaleway (`CloudPlatHaveWorkedWith`), Mistral Vibe
(`AICodeAgentHaveWorkedWith`). The three questions are multiple choice and not everyone answered them.

Denominators (decision 0012):
- one solution: respondents who answered the question where that solution is listed;
- "at least one French solution": respondents who answered at least one of the three questions.

No Streamlit here: every function takes a DataFrame and returns a DataFrame or a number.
"""

from __future__ import annotations

import pandas as pd

from so_app import multiselect, population
from so_app.reticences import filter_respondents, wilson_interval

__all__ = ["filter_respondents", "wilson_interval"]  # re-exported for the page

# Solution -> question where it is listed (exact published labels).
SOLUTIONS = {
    "Mistral AI": "LLMHaveWorkedWith",
    "OVHcloud": "CloudPlatHaveWorkedWith",
    "Scaleway": "CloudPlatHaveWorkedWith",
    "Mistral Vibe": "AICodeAgentHaveWorkedWith",
}
ANY_FRENCH = "Au moins une solution française"
INDICATORS = (ANY_FRENCH, *SOLUTIONS)
QUESTIONS = tuple(sorted(set(SOLUTIONS.values())))

# --- Profile groups -------------------------------------------------------------------------------
# Published categories are too fine for France (556 respondents to at least one of the questions):
# they are grouped so that most groups stay above population.MIN_N.

# Role in tool purchases (`PurchasePower`, multiple choice). A respondent is put in the highest role
# they ticked, in this order.
DECIDES = "Décide ou gère le budget"
EVALUATES = "Évalue ou recommande"
INFLUENCES = "Donne son avis"
NO_ROLE = "Aucun rôle dans le choix"
ROLE_RULES = (
    (DECIDES, ("I make the final decision to purchase tools", "I approve or manage budget for tools")),
    (EVALUATES, ("I evaluate, recommend, or shortlist tools",)),
    (INFLUENCES, ("I influence tool choices by giving feedback or requirements",)),
)
ROLE_ORDER = [DECIDES, EVALUATES, INFLUENCES, NO_ROLE]

ORG_SIZE_GROUPS = {
    "Just me - I am a freelancer, sole proprietor, etc.": "Seul (indépendant)",
    "Less than 20 employees": "Moins de 100 salariés",
    "20 to 99 employees": "Moins de 100 salariés",
    "100 to 499 employees": "100 à 999 salariés",
    "500 to 999 employees": "100 à 999 salariés",
    "1,000 to 4,999 employees": "1 000 salariés et plus",
    "5,000 to 9,999 employees": "1 000 salariés et plus",
    "10,000 or more employees": "1 000 salariés et plus",
}
ORG_SIZE_ORDER = ["Seul (indépendant)", "Moins de 100 salariés", "100 à 999 salariés", "1 000 salariés et plus"]

INDUSTRY_GROUPS = {
    "Software development": "Éditeur de logiciels",
    "IT services, consulting, systems integration, or managed services": "ESN et services informatiques",
    "Government": "Public, recherche, enseignement",
    "Scientific research": "Public, recherche, enseignement",
    "Education": "Public, recherche, enseignement",
    "Banking/financial services": "Banque, finance, assurance",
    "Fintech": "Banque, finance, assurance",
    "Insurance": "Banque, finance, assurance",
}
OTHER_INDUSTRY = "Autres secteurs"
INDUSTRY_ORDER = ["Éditeur de logiciels", "ESN et services informatiques", "Public, recherche, enseignement",
                  "Banque, finance, assurance", OTHER_INDUSTRY]

# Filter / breakdown name shown in the app -> column added by add_profile_columns, with its order.
PROFILE_DIMENSIONS = {
    "Rôle dans le choix des outils": ("PurchaseRole", ROLE_ORDER),
    "Taille de l'organisation": ("OrgSizeGroup", ORG_SIZE_ORDER),
    "Secteur": ("IndustryGroup", INDUSTRY_ORDER),
    "Expérience professionnelle": ("ExperienceBand", population.EXPERIENCE_LABELS),
}


def purchase_role(answer: object) -> object:
    """Highest role ticked at `PurchasePower` (see ROLE_RULES); NaN if the question was not answered."""
    if pd.isna(answer):
        return pd.NA
    ticked = {option.strip() for option in str(answer).split(multiselect.SEPARATOR)}
    for label, options in ROLE_RULES:
        if ticked & set(options):
            return label
    return NO_ROLE


def add_profile_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of df with the columns used by axis 6.

    - one boolean column per solution (True / False, NaN if its question was not answered),
    - ANY_FRENCH: True if at least one solution is selected, NaN if none of the three questions was answered,
    - PurchaseRole, OrgSizeGroup, IndustryGroup: grouped profiles (NaN if unknown),
    - ExperienceBand (from the shared module) if not already there.
    """
    out = df.copy()
    any_answered = pd.Series(False, index=out.index)
    any_french = pd.Series(False, index=out.index)
    for solution, question in SOLUTIONS.items():
        answered = out[question].notna()
        selected = multiselect.has_option(out[question], solution)
        out[solution] = selected.astype("boolean").where(answered, pd.NA)
        any_answered |= answered
        any_french |= selected
    out[ANY_FRENCH] = any_french.astype("boolean").where(any_answered, pd.NA)

    out["PurchaseRole"] = out["PurchasePower"].map(purchase_role)
    out["OrgSizeGroup"] = out["OrgSize"].map(ORG_SIZE_GROUPS)
    industry = out["Industry"].map(INDUSTRY_GROUPS)
    out["IndustryGroup"] = industry.where(industry.notna() | out["Industry"].isna(), OTHER_INDUSTRY)
    if "ExperienceBand" not in out.columns:
        out = population.add_experience_band(out)
    return out


def _share_row(part: pd.DataFrame, indicator: str) -> dict:
    answered = part[indicator].dropna()
    n, k = len(answered), int(answered.sum())
    low, high = wilson_interval(k, n)
    return {"n_answered": n, "n_using": k, "share": k / n if n else float("nan"),
            "ci_low": low, "ci_high": high, "reliable": population.is_reliable(n)}


def share_by_zone(df: pd.DataFrame, indicator: str = ANY_FRENCH) -> pd.DataFrame:
    """Share of respondents using `indicator` in each zone.

    Columns: Zone, n_answered, n_using, share, ci_low, ci_high, reliable.
    """
    rows = [{"Zone": zone, **_share_row(df[df["Zone"] == zone], indicator)} for zone in population.ZONES]
    return pd.DataFrame(rows)


def share_by_group(df: pd.DataFrame, dimension: str, indicator: str = ANY_FRENCH) -> pd.DataFrame:
    """Share using `indicator` in each group of a profile dimension, for France and Western Europe.

    `dimension` is a key of PROFILE_DIMENSIONS. Respondents whose profile is unknown are left out; groups
    with nobody are dropped. Columns: group, Zone, n_answered, n_using, share, ci_low, ci_high, reliable.
    """
    column, order = PROFILE_DIMENSIONS[dimension]
    rows = []
    for group in order:
        for zone in population.ZONES:
            part = df[(df[column] == group) & (df["Zone"] == zone)]
            row = _share_row(part, indicator)
            if row["n_answered"]:
                rows.append({"group": group, "Zone": zone, **row})
    columns = ["group", "Zone", "n_answered", "n_using", "share", "ci_low", "ci_high", "reliable"]
    return pd.DataFrame(rows, columns=columns)


def solutions_by_group(df: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """In one zone's data, share using each solution in each group of a dimension (each with its own denominator).

    Columns: group, solution, n_answered, n_using, share, reliable.
    """
    column, order = PROFILE_DIMENSIONS[dimension]
    rows = []
    for group in order:
        part = df[df[column] == group]
        for solution in SOLUTIONS:
            row = _share_row(part, solution)
            if row["n_answered"]:
                rows.append({"group": group, "solution": solution,
                             **{k: row[k] for k in ("n_answered", "n_using", "share", "reliable")}})
    return pd.DataFrame(rows, columns=["group", "solution", "n_answered", "n_using", "share", "reliable"])


def intervals_apart(a: pd.Series, b: pd.Series) -> bool:
    """True when the 95 % intervals of two rows (with ci_low / ci_high) do not overlap."""
    return bool(a["ci_low"] > b["ci_high"] or b["ci_low"] > a["ci_high"])


def deciders_vs_others(df: pd.DataFrame, indicator: str = ANY_FRENCH) -> pd.DataFrame:
    """Deciders vs everyone else who answered PurchasePower, inside each organisation size.

    Checks that the deciders' lead is not only an effect of organisation size (freelancers decide alone).
    Columns: OrgSizeGroup, share_deciders, share_others, n_deciders, n_others.
    """
    known = df[df["PurchaseRole"].notna() & df["OrgSizeGroup"].notna() & df[indicator].notna()]
    rows = []
    for size in ORG_SIZE_ORDER:
        part = known[known["OrgSizeGroup"] == size]
        dec, oth = part[part["PurchaseRole"] == DECIDES], part[part["PurchaseRole"] != DECIDES]
        rows.append({"OrgSizeGroup": size,
                     "share_deciders": dec[indicator].mean() if len(dec) else float("nan"),
                     "share_others": oth[indicator].mean() if len(oth) else float("nan"),
                     "n_deciders": len(dec), "n_others": len(oth)})
    return pd.DataFrame(rows)
