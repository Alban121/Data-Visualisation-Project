"""Tests of axis 2 (coding agents) on a small hand-made table where every result can be counted by hand."""

import matplotlib.pyplot as plt
import pandas as pd
import pytest

from so_app import agents, agents_charts, population

V, C, G = "Mistral Vibe", "Claude Code", "GitHub Copilot"


@pytest.fixture
def survey():
    rows = [
        # Country, used, wanted, WorkExp, Role, Employment, OrgSize, AISelect
        ("France", f"{V};{C}", f"{V};{C}", 1, "Developer, full-stack", "Employed", "20 to 99 employees",
         "AI coding assistants or coding agents"),
        ("France", f"{V}", None, 4, "Developer, back-end", "Employed", "10,000 or more employees",
         "AI coding assistants or coding agents"),
        ("France", f"{G}", f"{C}", 12, "Student", "Student", None, "General-purpose AI chat tools"),
        ("France", f"{G};{C}", f"{G}", 25, "Developer, full-stack", "Independent contractor, freelancer, or self-employed",
         "Just me - I am a freelancer, sole proprietor, etc.", "AI coding assistants or coding agents"),
        ("France", None, None, 3, None, "Employed", None, None),
        ("Germany", f"{C}", f"{V}", 7, "Developer, front-end", "Employed", "100 to 499 employees",
         "AI coding assistants or coding agents"),
        ("Germany", f"{G}", None, 8, "Data scientist", "Employed", "100 to 499 employees",
         "I don’t use AI tools"),
    ]
    df = pd.DataFrame(rows, columns=["Country", agents.USED, agents.WANTED, "WorkExp", "Role", "Employment",
                                     "OrgSize", agents.AI_SELECT])
    return agents.add_profile_columns(population.add_experience_band(population.keep_zones(df)))


def test_profile_columns(survey):
    assert survey["RoleGroup"].tolist()[:4] == ["Développeur full-stack", "Développeur back-end", "Étudiant",
                                                "Développeur full-stack"]
    assert pd.isna(survey["RoleGroup"].iloc[4])
    assert survey["RoleGroup"].iloc[6] == agents.OTHER_ROLE
    assert survey["OrgSizeGroup"].astype(object).iloc[0] == "Moins de 100 salariés"


def test_filters(survey):
    assert len(agents.filter_respondents(survey)) == 7
    assert len(agents.filter_respondents(survey, roles=["Développeur full-stack"])) == 2
    assert len(agents.filter_respondents(survey, experience=["0-2 ans", "3-5 ans"])) == 3
    assert agents.describe_filters(roles=["Étudiant"]) == "métier : Étudiant"


def test_adoption_uses_respondents_who_answered(survey):
    table = agents.coding_agent_adoption(survey)
    assert table.loc[population.FRANCE, "n_answered"] == 4  # the 5th left AISelect empty
    assert table.loc[population.FRANCE, "share"] == 0.75


def test_usage_and_intent_denominators(survey):
    table = agents.usage_and_intent(survey).set_index(["Zone", "agent"])
    vibe_fr = table.loc[(population.FRANCE, V)]
    assert (vibe_fr["n_used"], vibe_fr["n_used_answered"]) == (2, 4)
    assert (vibe_fr["n_wanted"], vibe_fr["n_wanted_answered"]) == (1, 3)
    # Nobody used Vibe in Western Europe, but one person wants it: the row exists with 0 used.
    vibe_eo = table.loc[(population.WESTERN_EUROPE, V)]
    assert vibe_eo["used_share"] == 0 and vibe_eo["n_used_answered"] == 2 and vibe_eo["wanted_share"] == 1.0


def test_france_vs_europe(survey):
    table = agents.france_vs_europe(survey).set_index("measure")
    assert table.loc["Utilisé l'an dernier", "share_france"] == 0.5
    assert pd.isna(table.loc["Utilisé l'an dernier", "ratio"])  # Western Europe share is 0


def test_retention_excludes_users_without_wish(survey):
    table = agents.retention(survey, [V, G]).set_index(["Zone", "agent"])
    # Vibe in France: 2 users, but only the first answered "wanted" (and kept it) -> 1/1
    assert table.loc[(population.FRANCE, V), "n_users"] == 1
    assert table.loc[(population.FRANCE, V), "retention"] == 1.0
    # Copilot in France: 2 users who answered "wanted", 1 keeps it
    assert table.loc[(population.FRANCE, G), "retention"] == 0.5
    assert not table.loc[(population.FRANCE, G), "reliable"]


def test_agents_per_user(survey):
    table = agents.agents_per_user(survey).set_index(["Zone", "group"])
    vibe = table.loc[(population.FRANCE, f"Utilisateurs de {V}")]
    assert vibe["n"] == 2 and vibe["mean_agents"] == 1.5 and vibe["share_single"] == 0.5


def test_companions(survey):
    table, info = agents.companions(survey)
    assert info == {"n_users": 2, "n_alone": 1, "share_alone": 0.5}
    assert table.set_index("agent").loc[C, "share"] == 0.5


def test_share_by_segment(survey):
    table = agents.share_by_segment(survey, "RoleGroup").set_index(["Zone", "segment"])
    assert table.loc[(population.FRANCE, "Développeur full-stack"), "share"] == 0.5
    assert table.loc[(population.FRANCE, "Développeur back-end"), "n_answered"] == 1


def test_wilson_interval_contains_share():
    low, high = agents.wilson_interval(50, 418)
    assert low < 50 / 418 < high
    assert round(low, 3) == 0.092 and round(high, 3) == 0.154


@pytest.mark.parametrize("make", [
    agents_charts.fig_france_vs_europe,
    agents_charts.fig_used_vs_wanted,
    agents_charts.fig_retention,
    agents_charts.fig_agents_per_user,
    lambda df: agents_charts.fig_share_by_segment(df, "ExperienceBand"),
])
def test_figures_build_on_small_data(survey, make):
    fig = make(survey)
    assert fig.axes[0].get_title(loc="left")
    plt.close(fig)


def test_pct_is_french():
    assert agents_charts.pct(0.123, 1) == "12,3 %"


def test_gap_title_only_states_a_ratio_when_intervals_do_not_overlap():
    def usage(k_fr, n_fr, k_eo, n_eo):
        return pd.DataFrame(
            {"n_used": [k_fr, k_eo], "n_used_answered": [n_fr, n_eo], "used_share": [k_fr / n_fr, k_eo / n_eo]},
            index=[population.FRANCE, population.WESTERN_EUROPE],
        )
    assert "2,9 fois plus" in agents_charts.gap_title(usage(50, 418, 135, 3311), V)
    assert "pas d'écart net" in agents_charts.gap_title(usage(2, 20, 30, 300), V)
    assert "fois moins" in agents_charts.gap_title(usage(72, 418, 837, 3311), V)
