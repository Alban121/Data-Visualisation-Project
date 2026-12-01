"""Axis 2: coding agents. Mistral Vibe compared with GitHub Copilot, Claude Code and the others.

Question for the DINUM: do developers in France have a place for a French coding agent, and where?

Every function takes the survey restricted to France and Western Europe (`population.keep_zones`,
with `population.add_experience_band`) and returns a pandas table with its counts, so that every
share can be shown with its denominator. No Streamlit here.
"""

from __future__ import annotations

import pandas as pd

from so_app import multiselect, population

USED = "AICodeAgentHaveWorkedWith"  # "Have you used ... in the past year?"
WANTED = "AICodeAgentWantToUseNext6Months"  # "Do you want to use ... in the next 6 months?"
AI_SELECT = "AISelect"  # "Do you currently use AI tools or AI agents in your role at work?"
CODING_AGENT_ANSWER = "AI coding assistants or coding agents"

FRENCH_AGENT = "Mistral Vibe"
# Agents shown by default: the French one and the four most used in France and Western Europe.
FOCUS_AGENTS = ["Mistral Vibe", "Claude Code", "GitHub Copilot", "OpenAI Codex", "Cursor"]

# ---------------------------------------------------------------------------
# Profile columns used by the filters
# ---------------------------------------------------------------------------

ROLE_GROUPS = {
    "Developer, full-stack": "Développeur full-stack",
    "Developer, back-end": "Développeur back-end",
    "Developer, front-end": "Développeur front-end",
    "Architect, software or solutions": "Architecte",
    "Student": "Étudiant",
}
OTHER_ROLE = "Autres métiers"

EMPLOYMENT_GROUPS = {
    "Employed": "Salarié",
    "Independent contractor, freelancer, or self-employed": "Indépendant",
    "Student": "Étudiant",
}
OTHER_EMPLOYMENT = "Autre situation"

ORG_SIZE_GROUPS = {
    "Just me - I am a freelancer, sole proprietor, etc.": "Indépendant (seul)",
    "Less than 20 employees": "Moins de 100 salariés",
    "20 to 99 employees": "Moins de 100 salariés",
    "100 to 499 employees": "100 à 999 salariés",
    "500 to 999 employees": "100 à 999 salariés",
    "1,000 to 4,999 employees": "1 000 salariés et plus",
    "5,000 to 9,999 employees": "1 000 salariés et plus",
    "10,000 or more employees": "1 000 salariés et plus",
}
ORG_SIZE_ORDER = ["Indépendant (seul)", "Moins de 100 salariés", "100 à 999 salariés", "1 000 salariés et plus"]

SEGMENTS = {
    "ExperienceBand": "Expérience professionnelle",
    "RoleGroup": "Métier",
    "EmploymentGroup": "Situation",
    "OrgSizeGroup": "Taille de l'organisation",
}


def add_profile_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with RoleGroup, EmploymentGroup and OrgSizeGroup (French labels, few groups)."""
    out = df.copy()
    out["RoleGroup"] = out["Role"].map(ROLE_GROUPS).where(out["Role"].notna())
    out.loc[out["Role"].notna() & out["RoleGroup"].isna(), "RoleGroup"] = OTHER_ROLE
    out["EmploymentGroup"] = out["Employment"].map(EMPLOYMENT_GROUPS).where(out["Employment"].notna())
    out.loc[out["Employment"].notna() & out["EmploymentGroup"].isna(), "EmploymentGroup"] = OTHER_EMPLOYMENT
    out["OrgSizeGroup"] = pd.Categorical(out["OrgSize"].map(ORG_SIZE_GROUPS), ORG_SIZE_ORDER, ordered=True)
    return out


def filter_respondents(
    df: pd.DataFrame,
    experience: list[str] | None = None,
    roles: list[str] | None = None,
    employment: list[str] | None = None,
    org_sizes: list[str] | None = None,
) -> pd.DataFrame:
    """Keep respondents matching every filter. An empty or None filter keeps everybody.

    A respondent who left the filtered question empty is dropped as soon as that filter is used.
    """
    mask = pd.Series(True, index=df.index)
    for column, values in (
        ("ExperienceBand", experience),
        ("RoleGroup", roles),
        ("EmploymentGroup", employment),
        ("OrgSizeGroup", org_sizes),
    ):
        if values:
            mask &= df[column].astype("object").isin(values)
    return df[mask]


def describe_filters(
    experience: list[str] | None = None,
    roles: list[str] | None = None,
    employment: list[str] | None = None,
    org_sizes: list[str] | None = None,
) -> str:
    """Short French description of the active filters, for the population caption."""
    parts = []
    for label, values in (
        ("expérience", experience),
        ("métier", roles),
        ("situation", employment),
        ("organisation", org_sizes),
    ):
        if values:
            parts.append(f"{label} : {', '.join(values)}")
    return " ; ".join(parts)


# ---------------------------------------------------------------------------
# 1. Context: how many respondents use coding agents at all
# ---------------------------------------------------------------------------


def coding_agent_adoption(df: pd.DataFrame) -> pd.DataFrame:
    """Per zone: share of respondents who say they use AI coding assistants or agents at work.

    Denominator: respondents of the zone who answered AISelect.
    """
    shares = multiselect.share_selecting(df, AI_SELECT, by="Zone")
    rows = shares[shares["option"] == CODING_AGENT_ANSWER]
    out = rows.set_index("Zone").reindex(population.ZONES)
    out["n_answered"] = shares.groupby("Zone")["n_answered"].first().reindex(population.ZONES)
    return out[["n_selecting", "n_answered", "share"]].fillna({"n_selecting": 0, "share": 0.0})


# ---------------------------------------------------------------------------
# 2. The market: used in the past year vs wanted for the next 6 months
# ---------------------------------------------------------------------------


def usage_and_intent(df: pd.DataFrame, agents: list[str] | None = None) -> pd.DataFrame:
    """Per zone and agent: share who used it and share who want to use it next.

    Two different denominators, both returned: respondents who answered the "used" question
    (n_used_answered) and respondents who answered the "wanted" question (n_wanted_answered).
    Every (zone, agent) pair is present, with 0 when nobody in the zone selected the agent,
    so that filters leaving a zone empty never break a figure.
    """
    if agents is None:
        agents = sorted(set(multiselect.split_options(df[USED])) | set(multiselect.split_options(df[WANTED])))
    index = pd.MultiIndex.from_product([population.ZONES, agents], names=["Zone", "agent"])
    out = pd.DataFrame(index=index)
    for prefix, column in (("used", USED), ("wanted", WANTED)):
        shares = multiselect.share_selecting(df, column, by="Zone").rename(columns={"option": "agent"})
        counts = shares.set_index(["Zone", "agent"])["n_selecting"].reindex(index).fillna(0).astype(int)
        answered = df[df[column].notna()].groupby("Zone").size().reindex(population.ZONES).fillna(0).astype(int)
        out[f"n_{prefix}"] = counts
        out[f"n_{prefix}_answered"] = answered.reindex(index.get_level_values("Zone")).to_numpy()
        denominators = out[f"n_{prefix}_answered"].replace(0, float("nan"))
        out[f"{prefix}_share"] = (out[f"n_{prefix}"] / denominators).fillna(0.0)
    out = out.reset_index()
    columns = ["Zone", "agent", "n_used", "n_used_answered", "used_share",
               "n_wanted", "n_wanted_answered", "wanted_share"]
    return out[columns].sort_values(["Zone", "used_share"], ascending=[True, False]).reset_index(drop=True)


def france_vs_europe(df: pd.DataFrame, agent: str = FRENCH_AGENT) -> pd.DataFrame:
    """For one agent: used and wanted shares in France and Western Europe, with the France/Europe ratio."""
    table = usage_and_intent(df, agents=[agent]).set_index("Zone").reindex(population.ZONES)
    fr, eo = table.loc[population.FRANCE], table.loc[population.WESTERN_EUROPE]
    rows = []
    for measure, label in (("used", "Utilisé l'an dernier"), ("wanted", "Voulu pour les 6 prochains mois")):
        share_fr, share_eo = fr[f"{measure}_share"], eo[f"{measure}_share"]
        rows.append(
            {
                "measure": label,
                "share_france": share_fr,
                "n_france": int(fr[f"n_{measure}_answered"]),
                "share_europe": share_eo,
                "n_europe": int(eo[f"n_{measure}_answered"]),
                "ratio": share_fr / share_eo if share_eo else float("nan"),
            }
        )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 3. Loyalty: among users of an agent, who wants to keep it?
# ---------------------------------------------------------------------------


def retention(df: pd.DataFrame, agents: list[str] | None = None) -> pd.DataFrame:
    """Per zone and agent: among respondents who used the agent and answered the "wanted" question,
    the share who want to keep using it in the next 6 months.

    This is the survey's "Admired" measure (AICodeAgentAdmired = used AND wanted), divided by the
    users who could express a wish. Users who left the "wanted" question empty are excluded.
    """
    agents = agents or sorted(multiselect.split_options(df[USED]).unique())
    answered_both = df[df[USED].notna() & df[WANTED].notna()]
    rows = []
    for zone, part in answered_both.groupby("Zone"):
        for agent in agents:
            users = multiselect.has_option(part[USED], agent)
            keep = users & multiselect.has_option(part[WANTED], agent)
            n_users = int(users.sum())
            rows.append(
                {
                    "Zone": zone,
                    "agent": agent,
                    "n_users": n_users,
                    "n_keep": int(keep.sum()),
                    "retention": keep.sum() / n_users if n_users else float("nan"),
                    "reliable": population.is_reliable(n_users),
                }
            )
    out = pd.DataFrame(rows, columns=["Zone", "agent", "n_users", "n_keep", "retention", "reliable"])
    return out.sort_values(["Zone", "retention"], ascending=[True, False]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 4. Who are Mistral Vibe users?
# ---------------------------------------------------------------------------


def agents_per_user(df: pd.DataFrame, agent: str = FRENCH_AGENT) -> pd.DataFrame:
    """Per zone: number of coding agents used, for users of `agent` and for other agent users.

    Returns mean and median number of agents, and the share using only one agent.
    """
    users = df[df[USED].notna()].copy()
    users["n_agents"] = multiselect.count_options(users[USED])
    users["group"] = multiselect.has_option(users[USED], agent).map(
        {True: f"Utilisateurs de {agent}", False: "Autres utilisateurs d'agents"}
    )
    out = users.groupby(["Zone", "group"]).agg(
        n=("n_agents", "size"),
        mean_agents=("n_agents", "mean"),
        median_agents=("n_agents", "median"),
        share_single=("n_agents", lambda s: (s == 1).mean()),
    )
    return out.reset_index()


def agents_count_distribution(
    df: pd.DataFrame, agent: str = FRENCH_AGENT, zone: str = population.FRANCE
) -> tuple[pd.DataFrame, pd.Series]:
    """Share of respondents using 1, 2, 3, 4 or 5+ agents, for users of `agent` and the others.

    Returns the table of shares (rows: number of agents, columns: group) and the size of each group.
    """
    users = df[(df["Zone"] == zone) & df[USED].notna()].copy()
    users["n_agents"] = multiselect.count_options(users[USED]).clip(upper=5)
    users["group"] = multiselect.has_option(users[USED], agent).map(
        {True: f"Utilisateurs de {agent}", False: "Autres utilisateurs d'agents"}
    )
    table = pd.crosstab(users["n_agents"], users["group"], normalize="columns")
    table.index = [f"{int(i)}" if i < 5 else "5 et plus" for i in table.index]
    counts = users["group"].value_counts()
    return table, counts


def companions(
    df: pd.DataFrame, agent: str = FRENCH_AGENT, zone: str = population.FRANCE
) -> tuple[pd.DataFrame, dict]:
    """Among users of `agent` in a zone: share who also use each other agent, and share using it alone."""
    users = df[(df["Zone"] == zone) & multiselect.has_option(df[USED], agent)]
    n = len(users)
    others = multiselect.split_options(users[USED])
    others = others[others != agent].value_counts()
    out = (others / n).rename("share").rename_axis("agent").reset_index() if n else pd.DataFrame(columns=["agent", "share"])
    out["n_users"] = n
    alone = int((multiselect.count_options(users[USED]) == 1).sum())
    return out, {"n_users": n, "n_alone": alone, "share_alone": alone / n if n else float("nan")}


def share_by_segment(df: pd.DataFrame, segment: str, agent: str = FRENCH_AGENT) -> pd.DataFrame:
    """Per zone and segment: share of agent users (answered the "used" question) who used `agent`."""
    answered = df[df[USED].notna() & df[segment].notna()].copy()
    answered["uses_agent"] = multiselect.has_option(answered[USED], agent)
    out = answered.groupby(["Zone", segment], observed=True).agg(
        n_answered=("uses_agent", "size"), n_users=("uses_agent", "sum"), share=("uses_agent", "mean")
    )
    out = out.reset_index().rename(columns={segment: "segment"})
    out["reliable"] = out["n_answered"].apply(population.is_reliable)
    return out


# ---------------------------------------------------------------------------
# Statistical support for the key comparisons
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


# ---------------------------------------------------------------------------
# Key figures for the page header
# ---------------------------------------------------------------------------


def key_figures(df: pd.DataFrame, agent: str = FRENCH_AGENT) -> dict:
    """The few numbers shown at the top of the page, each with its denominator."""
    usage = usage_and_intent(df, agents=[agent]).set_index("Zone").reindex(population.ZONES)
    fr, eo = usage.loc[population.FRANCE], usage.loc[population.WESTERN_EUROPE]
    ret = retention(df, [agent]).set_index("Zone").reindex(population.ZONES)

    def _int(value) -> int:
        return 0 if pd.isna(value) else int(value)

    return {
        "used_fr": fr["used_share"], "n_used_fr": _int(fr["n_used_answered"]),
        "used_eo": eo["used_share"], "n_used_eo": _int(eo["n_used_answered"]),
        "ratio_used": fr["used_share"] / eo["used_share"] if eo["used_share"] > 0 else float("nan"),
        "wanted_fr": fr["wanted_share"], "n_wanted_fr": _int(fr["n_wanted_answered"]),
        "retention_fr": ret.loc[population.FRANCE, "retention"],
        "n_users_fr": _int(ret.loc[population.FRANCE, "n_users"]),
    }
