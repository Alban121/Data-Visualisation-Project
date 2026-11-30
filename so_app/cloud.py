"""Axis 3: Cloud platforms — OVHcloud and Scaleway vs US hyperscalers.

Main questions (2026):
- `CloudPlatHaveWorkedWith` (multiple choice, `;`-separated)
- `CloudPlatWantToWorkWith` (multiple choice, `;`-separated)

No Streamlit here: every function takes a DataFrame and returns a DataFrame or numbers.
"""

from __future__ import annotations

import math

import pandas as pd

from so_app import multiselect, population

HAVE_COL = "CloudPlatHaveWorkedWith"
WANT_COL = "CloudPlatWantToWorkWith"

FRENCH_CLOUDS = ("OVHcloud", "Scaleway")
US_HYPERSCALERS = ("Amazon Web Services (AWS)", "Microsoft Azure", "Google Cloud")

SHORT_LABELS = {
    "Amazon Web Services (AWS)": "AWS",
    "Microsoft Azure": "Microsoft Azure",
    "Google Cloud": "Google Cloud",
    "OVHcloud": "OVHcloud (FR)",
    "Scaleway": "Scaleway (FR)",
    "Hetzner Cloud": "Hetzner (DE)",
    "DigitalOcean": "DigitalOcean",
    "Cloudflare": "Cloudflare",
    "Vercel": "Vercel",
    "Heroku": "Heroku",
}

DEFAULT_PLATFORMS = (
    "OVHcloud",
    "Scaleway",
   "Hetzner Cloud",
    "Amazon Web Services (AWS)",
    "Microsoft Azure",
    "Google Cloud",
)

ZONE_LABELS_EN = {
    population.FRANCE: "France",
    population.WESTERN_EUROPE: "Western Europe",
}

EXPERIENCE_LABELS_EN = {
    "0-2 ans": "0–2 yrs",
    "3-5 ans": "3–5 yrs",
    "6-10 ans": "6–10 yrs",
    "11-20 ans": "11–20 yrs",
    "21 ans et plus": "21+ yrs",
}
EXPERIENCE_ORDER_EN = ["0–2 yrs", "3–5 yrs", "6–10 yrs", "11–20 yrs", "21+ yrs"]

ORG_SIZE_GROUPS = {
    "Just me - I am a freelancer, sole proprietor, etc.": "Freelance / Solo",
    "Less than 20 employees": "< 100 employees",
    "20 to 99 employees": "< 100 employees",
    "100 to 499 employees": "100–999 employees",
    "500 to 999 employees": "100–999 employees",
    "1,000 to 4,999 employees": "1,000+ employees",
    "5,000 to 9,999 employees": "1,000+ employees",
    "10,000 or more employees": "1,000+ employees",
}
ORG_SIZE_ORDER = ["Freelance / Solo", "< 100 employees", "100–999 employees", "1,000+ employees"]

ROLE_GROUPS = {
    "Developer, full-stack": "Full-stack developer",
    "Developer, back-end": "Back-end developer",
    "Architect, software or solutions": "Software architect",
    "DevOps specialist": "DevOps / Cloud / Infra",
    "Cloud infrastructure engineer": "DevOps / Cloud / Infra",
    "System administrator": "DevOps / Cloud / Infra",
    "Site reliability engineer": "DevOps / Cloud / Infra",
    "Data engineer": "Data & AI",
    "Data scientist": "Data & AI",
    "AI/ML engineer": "Data & AI",
    "Engineering manager": "Management & Leadership",
    "Senior executive (C-suite, VP, etc.)": "Management & Leadership",
    "Founder or entrepreneur": "Management & Leadership",
}
ROLE_ORDER = [
    "Full-stack developer",
    "Back-end developer",
    "DevOps / Cloud / Infra",
    "Software architect",
    "Data & AI",
    "Other developer",
    "Management & Leadership",
    "Other role",
]

PROFILE_DIMENSIONS = {
    "Work experience": ("ExperienceBandEN", EXPERIENCE_ORDER_EN),
    "Organization size": ("OrgSizeGroup", ORG_SIZE_ORDER),
    "Role": ("RoleGroup", ROLE_ORDER),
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
    """Return a copy of df with English grouped profile columns and boolean cloud flags."""
    out = df.copy()
    if "ExperienceBand" not in out.columns and "WorkExp" in out.columns:
        out = population.add_experience_band(out)
    out["ExperienceBandEN"] = out["ExperienceBand"].astype(str).map(EXPERIENCE_LABELS_EN)
    out["OrgSizeGroup"] = out["OrgSize"].map(ORG_SIZE_GROUPS) if "OrgSize" in out.columns else pd.NA
    out["RoleGroup"] = out["Role"].map(_role_group) if "Role" in out.columns else pd.NA

    answered = out[HAVE_COL].notna()
    has_fr = pd.Series(False, index=out.index)
    for plat in FRENCH_CLOUDS:
        has_fr |= multiselect.has_option(out[HAVE_COL], plat)

    has_us = pd.Series(False, index=out.index)
    for plat in US_HYPERSCALERS:
        has_us |= multiselect.has_option(out[HAVE_COL], plat)

    out["HasFrenchCloud"] = has_fr.where(answered, pd.NA)
    out["HasUSCloud"] = has_us.where(answered, pd.NA)
    return out


def filter_respondents(df: pd.DataFrame, selections: dict[str, list[str]]) -> pd.DataFrame:
    """Keep respondents matching every non-empty filter selection."""
    mask = pd.Series(True, index=df.index)
    for column, values in selections.items():
        if values and column in df.columns:
            mask &= df[column].isin(values)
    return df[mask]


def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95 % Wilson confidence interval of a share k / n."""
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return (max(0.0, centre - half), min(1.0, centre + half))


def platform_shares(
    df: pd.DataFrame,
    column: str = HAVE_COL,
    platforms: tuple[str, ...] = DEFAULT_PLATFORMS,
    by: str = "Zone",
) -> pd.DataFrame:
    """Share of respondents selecting each cloud platform per group."""
    answered = df[df[column].notna()]
    raw = multiselect.share_selecting(answered, column, by=by)
    n_by_group = answered.groupby(by, observed=True).size().to_dict()

    rows = []
    for key, n in n_by_group.items():
        sub = raw[raw[by] == key].set_index("option") if not raw.empty else pd.DataFrame()
        for plat in platforms:
            k = int(sub.loc[plat, "n_selecting"]) if (not sub.empty and plat in sub.index) else 0
            low, high = wilson_interval(k, n)
            rows.append(
                {
                    by: key,
                    "zone_en": ZONE_LABELS_EN.get(str(key), str(key)),
                    "platform": plat,
                    "label": SHORT_LABELS.get(plat, plat),
                    "is_french": plat in FRENCH_CLOUDS,
                    "n_selecting": k,
                    "n_answered": int(n),
                    "share": k / n if n else math.nan,
                    "ci_low": low,
                    "ci_high": high,
                    "reliable": population.is_reliable(int(n)),
                }
            )
    cols = [
        by,
        "zone_en",
        "platform",
        "label",
        "is_french",
        "n_selecting",
        "n_answered",
        "share",
        "ci_low",
        "ci_high",
        "reliable",
    ]
    return pd.DataFrame(rows, columns=cols)


def gap_is_clear(shares: pd.DataFrame, platform: str) -> bool:
    """True when 95 % confidence intervals of France and Western Europe do not overlap."""
    rows = shares[shares["platform"] == platform].set_index("Zone")
    if not {population.FRANCE, population.WESTERN_EUROPE} <= set(rows.index):
        return False
    fr, eo = rows.loc[population.FRANCE], rows.loc[population.WESTERN_EUROPE]
    return bool(fr["ci_low"] > eo["ci_high"] or eo["ci_low"] > fr["ci_high"])


def french_cloud_cooccurrence(df: pd.DataFrame) -> pd.DataFrame:
    """Among respondents using OVHcloud or Scaleway, share who also use AWS, Azure or Google Cloud."""
    answered = df[df[HAVE_COL].notna()]
    rows = []
    for zone, part in answered.groupby("Zone", observed=True):
        fr_users = part[part["HasFrenchCloud"] == True]  # noqa: E712
        n_fr = len(fr_users)
        n_us = int((fr_users["HasUSCloud"] == True).sum()) if n_fr else 0  # noqa: E712
        n_only = n_fr - n_us
        rows.append(
            {
                "Zone": zone,
                "zone_en": ZONE_LABELS_EN.get(str(zone), str(zone)),
                "n_french_cloud": n_fr,
                "n_with_us": n_us,
                "share_with_us": (n_us / n_fr) if n_fr else math.nan,
                "n_only_french": n_only,
                "share_only_french": (n_only / n_fr) if n_fr else math.nan,
                "reliable": population.is_reliable(n_fr),
            }
        )
    return pd.DataFrame(rows)


def have_vs_want(df: pd.DataFrame, platforms: tuple[str, ...] = DEFAULT_PLATFORMS) -> pd.DataFrame:
    """Compare current usage (HaveWorkedWith) vs next-year desire (WantToWorkWith)."""
    have = platform_shares(df, column=HAVE_COL, platforms=platforms, by="Zone")
    want = platform_shares(df, column=WANT_COL, platforms=platforms, by="Zone")
    return pd.merge(
        have[["Zone", "zone_en", "platform", "label", "is_french", "n_selecting", "n_answered", "share", "reliable"]],
        want[["Zone", "platform", "n_selecting", "n_answered", "share", "reliable"]],
        on=["Zone", "platform"],
        suffixes=("_have", "_want"),
        how="outer",
    )


def french_cloud_by_profile(df: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """Share of respondents using at least one French cloud (OVHcloud or Scaleway) per profile group."""
    column, order = PROFILE_DIMENSIONS[dimension]
    sub = df[df[HAVE_COL].notna() & df[column].notna()]
    rows = []
    for group in order:
        part = sub[sub[column] == group]
        n = len(part)
        if n == 0:
            continue
        k = int((part["HasFrenchCloud"] == True).sum())  # noqa: E712
        rows.append(
            {
                "group": group,
                "n_answered": n,
                "n_french_cloud": k,
                "share": k / n,
                "reliable": population.is_reliable(n),
            }
        )
    return pd.DataFrame(rows, columns=["group", "n_answered", "n_french_cloud", "share", "reliable"])