from __future__ import annotations

import math

import pandas as pd

from so_app import population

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
    out["ExperienceBandEN"] = out["ExperienceBand"].map(EXPERIENCE_LABELS_EN) if "ExperienceBand" in out else pd.NA
    out["OrgSizeGroup"] = out["OrgSize"].map(ORG_SIZE_GROUPS) if "OrgSize" in out.columns else pd.NA
    out["RoleGroup"] = out["Role"].map(_role_group) if "Role" in out.columns else pd.NA

    answered = answered_mask(out[HAVE_COL])
    has_fr = pd.Series(False, index=out.index)
    for plat in FRENCH_CLOUDS:
        has_fr |= has_option(out[HAVE_COL], plat)

    has_us = pd.Series(False, index=out.index)
    for plat in US_HYPERSCALERS:
        has_us |= has_option(out[HAVE_COL], plat)

    out["HasFrenchCloud"] = has_fr.where(answered, pd.NA)
    out["HasUSCloud"] = has_us.where(answered, pd.NA)
    return out


def filter_respondents(df: pd.DataFrame, selections: dict[str, list[str]]) -> pd.DataFrame:
    """Keep respondents matching every non-empty filter selection."""
    mask = pd.Series(True, index=df.index)
    for column, values in selections.items():
        if values:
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
    answered = df[answered_mask(df[column])]
    n_by_group = answered.groupby(by, observed=True).size().to_dict()

    rows = []
    for key, n in n_by_group.items():
        answers = answered.loc[answered[by] == key, column]
        for plat in platforms:
            k = int(has_option(answers, plat).sum())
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
    return bool(fr["reliable"] and eo["reliable"] and (fr["ci_low"] > eo["ci_high"] or eo["ci_low"] > fr["ci_high"]))


def french_cloud_cooccurrence(df: pd.DataFrame) -> pd.DataFrame:
    """Among respondents using OVHcloud or Scaleway, share who also use AWS, Azure or Google Cloud."""
    answered = df[answered_mask(df[HAVE_COL])]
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
                "n_only_french": n_only,  # legacy key: no tracked US provider
                "share_only_french": (n_only / n_fr) if n_fr else math.nan,  # no tracked US provider; not exclusively French
                "reliable": population.is_reliable(n_fr),
            }
        )
    return pd.DataFrame(rows, columns=["Zone", "zone_en", "n_french_cloud", "n_with_us", "share_with_us", "n_only_french", "share_only_french", "reliable"])


def have_vs_want(df: pd.DataFrame, platforms: tuple[str, ...] = DEFAULT_PLATFORMS) -> pd.DataFrame:
    """Compare current usage (HaveWorkedWith) vs next-year desire (WantToWorkWith)."""
    have = platform_shares(df, column=HAVE_COL, platforms=platforms, by="Zone")
    want = platform_shares(df, column=WANT_COL, platforms=platforms, by="Zone")
    merged = pd.merge(
        have[["Zone", "zone_en", "platform", "label", "is_french", "n_selecting", "n_answered", "share", "reliable"]],
        want[["Zone", "platform", "n_selecting", "n_answered", "share", "reliable"]],
        on=["Zone", "platform"],
        suffixes=("_have", "_want"),
        how="outer",
    )
    merged["zone_en"] = merged["Zone"].map(ZONE_LABELS_EN)
    merged["label"] = merged["platform"].map(SHORT_LABELS)
    merged["is_french"] = merged["platform"].isin(FRENCH_CLOUDS)
    return merged


def french_cloud_by_profile(df: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """Share of respondents using at least one French cloud (OVHcloud or Scaleway) per profile group."""
    column, order = PROFILE_DIMENSIONS[dimension]
    sub = df[answered_mask(df[HAVE_COL]) & df[column].notna()]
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

def answered_mask(answers: pd.Series) -> pd.Series:
    """Exclude missing and blank cells; keep all valid technology answers."""
    return answers.notna() & answers.astype("string").str.strip().fillna("").ne("")


def has_option(answers: pd.Series, option: str) -> pd.Series:
    """Exact semicolon-delimited membership, one count per respondent."""
    return answers.fillna("").str.split(";").map(lambda opts: option in {o.strip() for o in opts})


def french_adoption(df: pd.DataFrame) -> pd.DataFrame:
    """Union of OVHcloud and Scaleway, with the shared question denominator."""
    rows = []
    for zone, part in df[answered_mask(df[HAVE_COL])].groupby("Zone", observed=True):
        n = len(part)
        k = int(part["HasFrenchCloud"].eq(True).sum())
        rows.append(dict(Zone=zone, n_answered=n, n_french_cloud=k, share=k/n,
                         reliable=population.is_reliable(n)))
    return pd.DataFrame(rows, columns=["Zone", "n_answered", "n_french_cloud", "share", "reliable"])


def paired_intentions(df: pd.DataFrame, zone: str) -> pd.DataFrame:
    """Interest among respondents answering both questions, by prior French-provider use.

    This is stated interest, not a forecast or actual migration.
    """
    part = df[df["Zone"].eq(zone) & answered_mask(df[HAVE_COL]) & answered_mask(df[WANT_COL])]
    rows = []
    for provider in FRENCH_CLOUDS:
        have = has_option(part[HAVE_COL], provider)
        want = has_option(part[WANT_COL], provider)
        for prior, label in [(True, "Past users"), (False, "No reported past use")]:
            group = have.eq(prior)
            n = int(group.sum())
            k = int((group & want).sum())
            rows.append(dict(platform=provider, group=label, n_answered=n, n_selecting=k,
                             share=k/n if n else math.nan, reliable=population.is_reliable(n)))
    return pd.DataFrame(rows)

# Mutually exclusive groups among all respondents to the past-use question.
ECOSYSTEM_GROUPS = (
    'French, no tracked US', 'French + tracked US',
    'Tracked US, no French', 'Neither of the five',
)


def ecosystem_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Partition each region; other cloud providers and tools may occur in every group."""
    rows = []
    for zone, part in df[answered_mask(df[HAVE_COL])].groupby('Zone', observed=True):
        fr = part.HasFrenchCloud.eq(True)
        us = part.HasUSCloud.eq(True)
        n = len(part)
        for group, mask in zip(ECOSYSTEM_GROUPS, (fr & ~us, fr & us, ~fr & us, ~fr & ~us)):
            k = int(mask.sum())
            rows.append(dict(Zone=zone, group=group, n_selecting=k, n_answered=n,
                             share=k/n, reliable=population.is_reliable(n)))
    return pd.DataFrame(rows, columns=['Zone','group','n_selecting','n_answered','share','reliable'])


def profiles_by_zone(df: pd.DataFrame, dimension: str) -> pd.DataFrame:
    """Comparable cloud-specific profile rates, missing groups omitted (not zero)."""
    frames = []
    for zone in population.ZONES:
        part = french_cloud_by_profile(df[df.Zone.eq(zone)], dimension)
        frames.append(part.assign(Zone=zone))
    return pd.concat(frames, ignore_index=True)


def question_populations(df: pd.DataFrame) -> pd.DataFrame:
    """Live counts per region, including zero-answer regions and matched answers."""
    have, want = answered_mask(df[HAVE_COL]), answered_mask(df[WANT_COL])
    rows = []
    for zone in population.ZONES:
        mask = df.Zone.eq(zone)
        rows.append(dict(Zone=zone, n_have=int((mask & have).sum()),
                         n_want=int((mask & want).sum()), n_both=int((mask & have & want).sum())))
    return pd.DataFrame(rows).set_index('Zone')


def regional_gaps(shares: pd.DataFrame) -> pd.DataFrame:
    """Observed France minus Western Europe differences, no claim of significance."""
    rows = []
    for provider, part in shares.groupby('platform', sort=False):
        by_zone = part.set_index('Zone')
        if set(population.ZONES).issubset(by_zone.index):
            fr, we = (by_zone.loc[z] for z in population.ZONES)
            rows.append(dict(platform=provider, gap_pp=100*(fr.share-we.share),
                             reliable=bool(fr.reliable and we.reliable)))
        else:
            rows.append(dict(platform=provider, gap_pp=math.nan, reliable=False))
    return pd.DataFrame(rows, columns=['platform','gap_pp','reliable'])


def co_use_insight(cooc: pd.DataFrame) -> str:
    rows = cooc.set_index('Zone')
    valid = [z for z in population.ZONES if z in rows.index and rows.loc[z,'n_french_cloud']>0]
    if not valid:
        return 'No French-provider users in the selected population.'
    parts = [f"{rows.loc[z,'share_with_us']:.1%} in {ZONE_LABELS_EN[z]} ({int(rows.loc[z,'n_with_us'])}/{int(rows.loc[z,'n_french_cloud'])})" for z in valid]
    text = 'Co-use with a tracked US provider: ' + '; '.join(parts) + '.'
    if any(not rows.loc[z,'reliable'] for z in valid):
        text += ' Small sample; interpret cautiously.'
    return text


def paired_interest_insight(paired: pd.DataFrame) -> str:
    rows = paired[paired.group.eq('No reported past use')]
    parts = [f'{r.platform}: {r.share:.1%} ({r.n_selecting}/{r.n_answered})' + (' [small sample]' if not r.reliable else '')
             for r in rows.itertuples() if r.n_answered > 0]
    return ('Among respondents without reported past use of each provider: ' + '; '.join(parts) + '.') if parts else 'No matched answers in the non-user groups.'


def profile_insight(table: pd.DataFrame) -> str:
    """Compare only groups observed on both sides with adequate denominators."""
    a = table[table.reliable & table.Zone.eq(population.FRANCE)].set_index('group')
    b = table[table.reliable & table.Zone.eq(population.WESTERN_EUROPE)].set_index('group')
    groups = a.index.intersection(b.index)
    if not len(groups):
        return 'No displayed profile has at least the sample threshold in both regions.'
    gaps = a.loc[groups,'share'] - b.loc[groups,'share']
    if (gaps > 0).all():
        return f'French-provider use is higher in France in all {len(groups)} comparable displayed group(s). Descriptive comparison only.'
    if (gaps < 0).all():
        return f'French-provider use is lower in France in all {len(groups)} comparable displayed group(s). Descriptive comparison only.'
    return f'Observed regional gaps vary across the {len(groups)} comparable displayed group(s), or include ties. Descriptive comparison only.'
