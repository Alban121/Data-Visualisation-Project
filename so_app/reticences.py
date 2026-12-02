"""Axis 5: reluctance towards AI. Why do respondents avoid AI tools at work or school?

Main question: `AIAvoid` (2026), single choice: "Do you try to avoid using AI tools or agents at work or
school? Select the option below that most accurately reflects your reasoning." Each respondent gives one
answer, so the shares of a group add up to 100 %.

Second question: `AISelect` (multiple choice), used to tell AI users from non-users.

No Streamlit here: every function takes a DataFrame and returns a DataFrame or a number.
Definitions are written in decision 0010.
"""

from __future__ import annotations

import math

import pandas as pd

from so_app import population
from so_app.population import filter_by_selections as filter_respondents  # noqa: F401  (shared)
from so_app.stats import wilson_interval  # noqa: F401  (shared, re-exported)

AVOID = "AIAvoid"
AI_TOOLS = "AISelect"
NO_AI_TOOLS = "I don’t use AI tools"  # typographic apostrophe, as published

NOT_AVOIDING = "I do not avoid using AI at work or school"

# Published answer -> label shown in the app, in display order (not avoiding first, then the reasons).
REASON_LABELS = {
    NOT_AVOIDING: "Does not avoid AI",
    "Concern over losing job skills or training an AI to replace you": "Fear of losing skills or being replaced",
    "Moral or ethical concerns": "Moral or ethical reasons",
    "Environmental concerns": "Environmental reasons",
    "Issues with privacy or security": "Privacy or security",
    "Difficulty or lack of training": "Difficulty or lack of training",
    "Other, please specify:": "Other reason",
}
REASONS = tuple(REASON_LABELS.values())
NOT_AVOIDING_LABEL = REASON_LABELS[NOT_AVOIDING]
AVOIDING_REASONS = REASONS[1:]  # every answer except "does not avoid"

# --- Profile groups -------------------------------------------------------------------------------
# The published categories are too fine for France (551 respondents to AIAvoid, 36 roles, 8 company
# sizes): they are grouped so that most groups stay above population.MIN_N.

EMPLOYMENT_GROUPS = {
    "Employed": "Employed",
    "Independent contractor, freelancer, or self-employed": "Freelancer",
    "Student": "Student",
}
EMPLOYMENT_ORDER = ["Employed", "Freelancer", "Student", "Other"]

AGE_GROUPS = {
    "Under 18 years old": "Under 25",
    "18-24 years old": "Under 25",
    "25-34 years old": "25-34",
    "35-44 years old": "35-44",
    "45-54 years old": "45 and over",
    "55-64 years old": "45 and over",
    "65 years or older": "45 and over",
}
AGE_ORDER = ["Under 25", "25-34", "35-44", "45 and over"]

ORG_SIZE_GROUPS = population.ORG_SIZE_GROUPS
ORG_SIZE_ORDER = population.ORG_SIZE_ORDER

ROLE_GROUPS = {
    "Developer, full-stack": "Full-stack developer",
    "Developer, back-end": "Back-end developer",
    "Architect, software or solutions": "Architect",
    "Data engineer": "Data and AI",
    "Data scientist": "Data and AI",
    "AI/ML engineer": "Data and AI",
    "Data or business analyst": "Data and AI",
    "Applied scientist": "Data and AI",
    "Student": "Student, research, teaching",
    "Academic researcher": "Student, research, teaching",
    "Educator or instructor": "Student, research, teaching",
    "Engineering manager": "Management",
    "Senior executive (C-suite, VP, etc.)": "Management",
    "Founder or entrepreneur": "Management",
    "Project manager": "Management",
    "Product manager": "Management",
}
ROLE_ORDER = [
    "Full-stack developer",
    "Back-end developer",
    "Other developer",
    "Architect",
    "Data and AI",
    "Student, research, teaching",
    "Management",
    "Other role",
]

# Annual compensation converted to USD by Stack Overflow. Values outside this range are not plausible
# full-time pay (e.g. 61 USD) and are left out of the salary groups (same bounds as the ESN framing).
COMP_MIN, COMP_MAX = 10_000, 400_000
COMP_BINS = [COMP_MIN, 40_000, 60_000, 90_000, COMP_MAX]
COMP_ORDER = ["Under $40k", "$40k to $60k", "$60k to $90k", "$90k and over"]

# Filter / breakdown name shown in the app -> column added by add_profile_columns, with its order.
PROFILE_DIMENSIONS = {
    "Professional experience": ("ExperienceBand", population.EXPERIENCE_LABELS),
    "Age": ("AgeGroup", AGE_ORDER),
    "Employment status": ("EmploymentGroup", EMPLOYMENT_ORDER),
    "Organisation size": ("OrgSizeGroup", ORG_SIZE_ORDER),
    "Role": ("RoleGroup", ROLE_ORDER),
    "Annual salary (USD)": ("CompBand", COMP_ORDER),
}


def _role_group(role: object) -> object:
    if pd.isna(role):
        return pd.NA
    if role in ROLE_GROUPS:
        return ROLE_GROUPS[role]
    if str(role).startswith("Developer, "):
        return "Other developer"
    return "Other role"


def add_profile_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of df with the columns used by axis 5.

    - Reason: French label of the AIAvoid answer (NaN if not answered),
    - UsesAI: True if the respondent selected at least one AI tool in AISelect, False if their only
      answer is "I don't use AI tools", NaN if they did not answer AISelect,
    - AgeGroup, EmploymentGroup, OrgSizeGroup, RoleGroup, CompBand: grouped profiles (NaN if unknown).
    """
    out = df.copy()
    out["Reason"] = out[AVOID].map(REASON_LABELS)

    answered_tools = out[AI_TOOLS].notna()
    only_no_ai = out[AI_TOOLS] == NO_AI_TOOLS
    uses = pd.Series(pd.NA, index=out.index, dtype="boolean")
    uses[answered_tools] = ~only_no_ai[answered_tools]
    out["UsesAI"] = uses

    out["AgeGroup"] = out["Age"].map(AGE_GROUPS)
    employment = out["Employment"].map(EMPLOYMENT_GROUPS)
    out["EmploymentGroup"] = employment.where(employment.notna() | out["Employment"].isna(), "Other")
    out["OrgSizeGroup"] = out["OrgSize"].map(ORG_SIZE_GROUPS)
    out["RoleGroup"] = out["Role"].map(_role_group)
    comp = pd.to_numeric(out["ConvertedCompYearly"], errors="coerce")
    out["CompBand"] = pd.cut(comp, COMP_BINS, labels=COMP_ORDER, right=False)
    if "ExperienceBand" not in out.columns:
        out = population.add_experience_band(out)
    return out


def reason_shares(df: pd.DataFrame, by: str = "Zone") -> pd.DataFrame:
    """Share of each AIAvoid answer, per group.

    Denominator: respondents of the group who answered AIAvoid (n_answered). One row per (group, reason),
    with every reason present even when nobody chose it. Columns: by, reason, n_reason, n_answered, share,
    ci_low, ci_high, reliable.
    """
    answered = df[df["Reason"].notna()]
    rows = []
    for key, part in answered.groupby(by, observed=True):
        counts = part["Reason"].value_counts()
        n = len(part)
        for reason in REASONS:
            k = int(counts.get(reason, 0))
            low, high = wilson_interval(k, n)
            rows.append({by: key, "reason": reason, "n_reason": k, "n_answered": n, "share": k / n,
                         "ci_low": low, "ci_high": high, "reliable": population.is_reliable(n)})
    columns = [by, "reason", "n_reason", "n_answered", "share", "ci_low", "ci_high", "reliable"]
    return pd.DataFrame(rows, columns=columns)


def gap_is_clear(shares: pd.DataFrame, reason: str) -> bool:
    """True when the 95% intervals of France and Western Europe do not overlap for this reason."""
    rows = shares[shares["reason"] == reason].set_index("Zone")
    if not {population.FRANCE, population.WESTERN_EUROPE} <= set(rows.index):
        return False
    fr, eo = rows.loc[population.FRANCE], rows.loc[population.WESTERN_EUROPE]
    return bool(fr["ci_low"] > eo["ci_high"] or eo["ci_low"] > fr["ci_high"])


def ai_use_by_reason(df: pd.DataFrame) -> pd.DataFrame:
    """For each AIAvoid answer, the share of respondents who still use AI tools.

    Denominator: respondents who answered both AIAvoid and AISelect. Columns: reason, n_answered,
    n_using, share_using, reliable. Reasons nobody chose are left out.
    """
    both = df[df["Reason"].notna() & df["UsesAI"].notna()]
    rows = []
    for reason in REASONS:
        part = both[both["Reason"] == reason]
        n = len(part)
        if n == 0:
            continue
        k = int(part["UsesAI"].sum())
        rows.append({"reason": reason, "n_answered": n, "n_using": k, "share_using": k / n,
                     "reliable": population.is_reliable(n)})
    return pd.DataFrame(rows, columns=["reason", "n_answered", "n_using", "share_using", "reliable"])


def reason_share_by_profile(df: pd.DataFrame, dimension: str, reason: str) -> pd.DataFrame:
    """Share of respondents giving `reason`, in each group of a profile dimension.

    `dimension` is a key of PROFILE_DIMENSIONS. Denominator: respondents of the group who answered AIAvoid.
    Respondents whose profile is unknown are left out. Groups are returned in display order, empty ones
    dropped. Columns: group, n_answered, n_reason, share, reliable.
    """
    column, order = PROFILE_DIMENSIONS[dimension]
    shares = reason_shares(df[df[column].notna()], by=column)
    shares = shares[shares["reason"] == reason].rename(columns={column: "group"})
    shares["group"] = pd.Categorical(shares["group"].astype(str), categories=order, ordered=True)
    shares = shares.sort_values("group")
    return shares[["group", "n_answered", "n_reason", "share", "reliable"]].reset_index(drop=True)


def top_avoiding_reason(shares: pd.DataFrame, zone: str) -> pd.Series:
    """The most cited reason for avoiding AI in a zone (row of reason_shares)."""
    rows = shares[(shares["Zone"] == zone) & shares["reason"].isin(AVOIDING_REASONS)]
    return rows.sort_values("share", ascending=False).iloc[0]

