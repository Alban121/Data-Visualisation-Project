"""Tests of axis 6 (who chooses French solutions?) on a small hand-made survey, so the expected values are known."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import pandas as pd
import pytest

from so_app import choix, choix_charts, population
from so_app.population import FRANCE, WESTERN_EUROPE

DECIDE = "I make the final decision to purchase tools"
EVAL = "I evaluate, recommend, or shortlist tools"
INFL = "I influence tool choices by giving feedback or requirements"
NONE_ROLE = "I do not have a role in choosing or using software tools at my organization"


def make_survey() -> pd.DataFrame:
    rows = [
        # Country, LLM, Cloud, Agent, PurchasePower, OrgSize, Industry, WorkExp
        ("France", "Mistral AI;OpenAI GPT", "AWS", None, f"{EVAL};{DECIDE}", "20 to 99 employees", "Fintech", 10),
        ("France", "OpenAI GPT", "OVHcloud;AWS", "Claude Code", INFL, "10,000 or more employees", "Energy", 3),
        ("France", "OpenAI GPT", None, None, NONE_ROLE, "Just me - I am a freelancer, sole proprietor, etc.",
         "Software development", 1),
        ("France", None, None, None, None, None, None, 5),  # answered none of the three questions
        ("Germany", "OpenAI GPT", "AWS", "Mistral Vibe", EVAL, "20 to 99 employees", "Government", 12),
        ("Spain", "OpenAI GPT", None, None, DECIDE, "100 to 499 employees", None, 25),
        ("United States of America", "Mistral AI", None, None, DECIDE, None, None, 5),
    ]
    columns = ["Country", "LLMHaveWorkedWith", "CloudPlatHaveWorkedWith", "AICodeAgentHaveWorkedWith",
               "PurchasePower", "OrgSize", "Industry", "WorkExp"]
    return choix.add_profile_columns(population.keep_zones(pd.DataFrame(rows, columns=columns)))


def test_purchase_role_takes_highest_role():
    assert choix.purchase_role(f"{INFL};{DECIDE}") == choix.DECIDES
    assert choix.purchase_role(f"{INFL};{EVAL}") == choix.EVALUATES
    assert choix.purchase_role(INFL) == choix.INFLUENCES
    assert choix.purchase_role(f"{NONE_ROLE};I use tools selected by others") == choix.NO_ROLE
    assert pd.isna(choix.purchase_role(None))


def test_add_profile_columns_flags_and_missing_answers():
    df = make_survey()
    assert len(df) == 6  # the US respondent is out of the zones
    fr = df[df["Zone"] == FRANCE].reset_index(drop=True)
    assert list(fr[choix.ANY_FRENCH].astype(object)) == [True, True, False, pd.NA]
    # OVHcloud is unknown (NaN) when the cloud question was not answered
    assert pd.isna(fr.loc[0, "Mistral Vibe"]) and fr.loc[0, "Mistral AI"]
    assert fr.loc[1, "OVHcloud"] and not fr.loc[1, "Scaleway"]
    assert list(fr["IndustryGroup"].astype(object)[:3]) == ["Banque, finance, assurance", choix.OTHER_INDUSTRY,
                                                            "Éditeur de logiciels"]


def test_share_by_zone_uses_respondents_who_answered():
    shares = choix.share_by_zone(make_survey()).set_index("Zone")
    assert shares.loc[FRANCE, "n_answered"] == 3
    assert shares.loc[FRANCE, "share"] == pytest.approx(2 / 3)
    assert shares.loc[WESTERN_EUROPE, "n_answered"] == 2
    assert shares.loc[WESTERN_EUROPE, "share"] == pytest.approx(1 / 2)
    assert not shares["reliable"].any()


def test_share_by_group_and_solutions():
    df = make_survey()
    roles = choix.share_by_group(df, "Rôle dans le choix des outils")
    fr = roles[roles["Zone"] == FRANCE].set_index("group")
    assert fr.loc[choix.DECIDES, "share"] == 1.0
    assert fr.loc[choix.NO_ROLE, "share"] == 0.0
    sol = choix.solutions_by_group(df[df["Zone"] == FRANCE], "Taille de l'organisation")
    ovh = sol[(sol["solution"] == "OVHcloud")].set_index("group")
    assert ovh.loc["1 000 salariés et plus", "share"] == 1.0
    assert ovh.loc["1 000 salariés et plus", "n_answered"] == 1


def test_deciders_vs_others():
    check = choix.deciders_vs_others(make_survey()[lambda d: d["Zone"] == FRANCE]).set_index("OrgSizeGroup")
    assert check.loc["Moins de 100 salariés", "n_deciders"] == 1
    assert check.loc["Moins de 100 salariés", "share_deciders"] == 1.0
    assert check.loc["1 000 salariés et plus", "n_others"] == 1


def test_figures_build_and_titles_do_not_overclaim():
    df = make_survey()
    roles = choix.share_by_group(df, "Rôle dans le choix des outils")
    # every group is under 30 respondents: the title must not claim a gap
    assert "trop peu" in choix_charts.group_title(roles, choix.ANY_FRENCH)
    fig = choix_charts.fig_share_by_group(roles, "Rôle dans le choix des outils", choix.ANY_FRENCH)
    assert fig.axes
    sol = choix.solutions_by_group(df[df["Zone"] == FRANCE], "Secteur")
    fig2 = choix_charts.fig_solutions_by_group(sol, "Secteur", FRANCE)
    assert len(fig2.axes) == len(choix.SOLUTIONS)
