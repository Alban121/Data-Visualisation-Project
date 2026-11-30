"""Axis 1: generative AI. Mistral AI compared with the American model vendors (OpenAI, Anthropic, Google...).

Question for the DINUM: do developers in France use and want a French model vendor, and do they use it
instead of the American ones or alongside them?

Survey question (2026): "Which LLM model vendors for AI tools have you used for work in the past year?
Which would you like to use next year?" Three columns:
- LLMHaveWorkedWith: vendors used in the past year,
- LLMWantToWorkWith: vendors wanted for next year,
- LLMAdmired: published by Stack Overflow as the intersection of the two (used AND wanted).

Every function takes the survey restricted to France and Western Europe (`population.keep_zones`,
with `population.add_experience_band`) and returns a pandas table with its counts, so that every
share can be shown with its denominator. No Streamlit here.
"""

from __future__ import annotations

import pandas as pd

from so_app import multiselect, population

USED = "LLMHaveWorkedWith"
WANTED = "LLMWantToWorkWith"
ADMIRED = "LLMAdmired"

FRENCH_VENDOR = "Mistral AI"
# American vendors of the answer list. Used to tell whether Mistral users also use an American model.
US_VENDORS = ("OpenAI", "Anthropic", "Google AI", "Microsoft", "Meta AI", "xAI")


# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------


def filter_respondents(df: pd.DataFrame, experience: list[str] | None = None) -> pd.DataFrame:
    """Keep respondents in the chosen experience bands. An empty or None filter keeps everybody.

    A respondent who did not give their professional experience is dropped as soon as the filter is used.
    """
    if not experience:
        return df
    return df[df["ExperienceBand"].astype("object").isin(experience)]


def all_vendors(df: pd.DataFrame) -> list[str]:
    """Every vendor cited as used, most cited first (the 'Other' answer is left out)."""
    counts = multiselect.split_options(df[USED]).value_counts()
    return [v for v in counts.index if not v.startswith("Other")]


# ---------------------------------------------------------------------------
# 1. Usage and intent: used in the past year vs wanted for next year
# ---------------------------------------------------------------------------


def usage_and_intent(df: pd.DataFrame, vendors: list[str] | None = None) -> pd.DataFrame:
    """Per zone and vendor: share who used it and share who want it next year.

    Two denominators, both returned: respondents of the zone who answered the "used" question
    (n_used_answered) and those who answered the "wanted" question (n_wanted_answered).
    Every (zone, vendor) pair is present, with 0 when nobody selected the vendor, so that a filter
    leaving a zone empty never breaks a figure.
    """
    if vendors is None:
        vendors = sorted(set(multiselect.split_options(df[USED])) | set(multiselect.split_options(df[WANTED])))
    index = pd.MultiIndex.from_product([population.ZONES, vendors], names=["Zone", "vendor"])
    out = pd.DataFrame(index=index)
    for prefix, column in (("used", USED), ("wanted", WANTED)):
        shares = multiselect.share_selecting(df, column, by="Zone").rename(columns={"option": "vendor"})
        counts = shares.set_index(["Zone", "vendor"])["n_selecting"].reindex(index).fillna(0).astype(int)
        answered = df[df[column].notna()].groupby("Zone").size().reindex(population.ZONES).fillna(0).astype(int)
        out[f"n_{prefix}"] = counts
        out[f"n_{prefix}_answered"] = answered.reindex(index.get_level_values("Zone")).to_numpy()
        denominators = out[f"n_{prefix}_answered"].replace(0, float("nan"))
        out[f"{prefix}_share"] = (out[f"n_{prefix}"] / denominators).fillna(0.0)
    columns = ["Zone", "vendor", "n_used", "n_used_answered", "used_share",
               "n_wanted", "n_wanted_answered", "wanted_share"]
    out = out.reset_index()[columns]
    return out.sort_values(["Zone", "used_share"], ascending=[True, False]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 2. Loyalty and attraction
# ---------------------------------------------------------------------------


def loyalty(df: pd.DataFrame, vendors: list[str] | None = None) -> pd.DataFrame:
    """Per zone and vendor, among respondents who answered BOTH questions:

    - retention: among users of the vendor, share who want it again next year
      (the survey's LLMAdmired divided by the users);
    - attraction: among non-users, share who want it next year (how much the vendor attracts newcomers).

    Respondents who left one of the two questions empty are excluded: they could not express a wish.
    """
    vendors = vendors or sorted(multiselect.split_options(df[USED]).unique())
    answered_both = df[df[USED].notna() & df[WANTED].notna()]
    rows = []
    for zone in population.ZONES:
        part = answered_both[answered_both["Zone"] == zone]
        for vendor in vendors:
            used = multiselect.has_option(part[USED], vendor)
            wanted = multiselect.has_option(part[WANTED], vendor)
            n_users, n_non_users = int(used.sum()), int((~used).sum())
            n_keep, n_attracted = int((used & wanted).sum()), int((~used & wanted).sum())
            rows.append(
                {
                    "Zone": zone,
                    "vendor": vendor,
                    "n_users": n_users,
                    "n_keep": n_keep,
                    "retention": n_keep / n_users if n_users else float("nan"),
                    "n_non_users": n_non_users,
                    "n_attracted": n_attracted,
                    "attraction": n_attracted / n_non_users if n_non_users else float("nan"),
                    "reliable": population.is_reliable(n_users),
                }
            )
    columns = ["Zone", "vendor", "n_users", "n_keep", "retention", "n_non_users", "n_attracted", "attraction",
               "reliable"]
    out = pd.DataFrame(rows, columns=columns)
    return out.sort_values(["Zone", "n_users"], ascending=[True, False]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 3. Instead of the American vendors, or alongside them?
# ---------------------------------------------------------------------------


def alongside_us_vendors(df: pd.DataFrame, vendor: str = FRENCH_VENDOR) -> pd.DataFrame:
    """Per zone, among users of `vendor`: how many also used at least one American vendor.

    Three exclusive groups: also an American vendor / only non-American others / this vendor alone.
    If `vendor` is itself American, "also an American vendor" means another American vendor.
    """
    rows = []
    for zone in population.ZONES:
        part = df[(df["Zone"] == zone) & multiselect.has_option(df[USED], vendor)]
        options = part[USED].str.split(multiselect.SEPARATOR)
        others = options.apply(lambda opts: [o for o in opts if o != vendor])
        with_us = others.apply(lambda opts: any(o in US_VENDORS for o in opts))
        alone = others.str.len() == 0
        n = len(part)
        n_with_us, n_alone = int(with_us.sum()), int(alone.sum())
        rows.append(
            {
                "Zone": zone,
                "n_users": n,
                "n_with_us": n_with_us,
                "share_with_us": n_with_us / n if n else float("nan"),
                "n_other_only": n - n_with_us - n_alone,
                "share_other_only": (n - n_with_us - n_alone) / n if n else float("nan"),
                "n_alone": n_alone,
                "share_alone": n_alone / n if n else float("nan"),
            }
        )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Statistical support and key figures
# ---------------------------------------------------------------------------


def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% confidence interval of a share k/n (Wilson method, valid for small n and shares near 0)."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * ((p * (1 - p) / n + z**2 / (4 * n**2)) ** 0.5) / denom
    return max(0.0, float(centre - half)), min(1.0, float(centre + half))


def gap_is_clear(df: pd.DataFrame, vendor: str = FRENCH_VENDOR) -> bool:
    """True when the 95% intervals of the "used" share in France and Western Europe do not overlap."""
    usage = usage_and_intent(df, vendors=[vendor]).set_index("Zone").reindex(population.ZONES)
    fr, eo = usage.loc[population.FRANCE], usage.loc[population.WESTERN_EUROPE]
    fr_low, fr_high = wilson_interval(int(fr["n_used"]), int(fr["n_used_answered"]))
    eo_low, eo_high = wilson_interval(int(eo["n_used"]), int(eo["n_used_answered"]))
    return bool(fr_low > eo_high or eo_low > fr_high)


def key_figures(df: pd.DataFrame, vendor: str = FRENCH_VENDOR) -> dict:
    """The few numbers shown at the top of the page, each with its denominator."""
    usage = usage_and_intent(df, vendors=[vendor]).set_index("Zone").reindex(population.ZONES)
    fr, eo = usage.loc[population.FRANCE], usage.loc[population.WESTERN_EUROPE]
    along = alongside_us_vendors(df, vendor).set_index("Zone")
    return {
        "used_fr": fr["used_share"], "n_used_fr": int(fr["n_used_answered"]),
        "used_eo": eo["used_share"], "n_used_eo": int(eo["n_used_answered"]),
        "ratio_used": fr["used_share"] / eo["used_share"] if eo["used_share"] > 0 else float("nan"),
        "gap_is_clear": gap_is_clear(df, vendor),
        "with_us_fr": along.loc[population.FRANCE, "share_with_us"],
        "n_users_fr": int(along.loc[population.FRANCE, "n_users"]),
    }
