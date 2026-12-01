"""Tests of axis 5 (reluctance towards AI) on a small hand-made survey, so the expected values are known."""

from __future__ import annotations

import math

import matplotlib

matplotlib.use("Agg")

import pandas as pd
import pytest

from so_app import population, reticences, reticences_charts
from so_app.population import FRANCE, WESTERN_EUROPE

NOT = "I do not avoid using AI at work or school"
ETHICS = "Moral or ethical concerns"
ENV = "Environmental concerns"
NO_AI = "I don’t use AI tools"
CHAT = "General-purpose AI chat tools"


def make_survey() -> pd.DataFrame:
    rows = [
        # Country, AIAvoid, AISelect, Age, Employment, OrgSize, Role, Comp, WorkExp
        ("France", NOT, CHAT, "25-34 years old", "Employed", "20 to 99 employees", "Developer, full-stack", 50_000, 4),
        ("France", ETHICS, NO_AI, "35-44 years old", "Employed", "10,000 or more employees", "Data scientist", 80_000, 12),
        ("France", ETHICS, CHAT, "18-24 years old", "Student", None, "Student", None, 0),
        ("France", ENV, f"{CHAT};{NO_AI}", "Prefer not to say", "Retired", "I don’t know", "Developer, mobile", 61, 30),
        ("France", None, CHAT, "25-34 years old", "Employed", None, "Developer, back-end", None, 3),
        ("Germany", NOT, CHAT, "25-34 years old", "Employed", "20 to 99 employees", "Developer, back-end", 70_000, 5),
        ("Spain", NOT, None, "45-54 years old", "Employed", "100 to 499 employees", "Engineering manager", 500_000, 25),
        ("Italy", ENV, NO_AI, "25-34 years old", "Independent contractor, freelancer, or self-employed",
         "Just me - I am a freelancer, sole proprietor, etc.", "Other (please specify):", 30_000, 8),
        ("United States of America", ETHICS, CHAT, "25-34 years old", "Employed", None, None, None, 5),
    ]
    columns = ["Country", "AIAvoid", "AISelect", "Age", "Employment", "OrgSize", "Role", "ConvertedCompYearly",
               "WorkExp"]
    df = pd.DataFrame(rows, columns=columns)
    return reticences.add_profile_columns(population.add_experience_band(population.keep_zones(df)))


@pytest.fixture()
def survey() -> pd.DataFrame:
    return make_survey()


def test_profile_columns(survey):
    fr = survey[survey["Country"] == "France"].reset_index(drop=True)
    assert fr.loc[0, "Reason"] == reticences.NOT_AVOIDING_LABEL
    assert pd.isna(fr.loc[4, "Reason"])
    # Only "I don't use AI tools" -> not a user; a tool selected, even with "I don't use", -> user.
    assert list(fr["UsesAI"]) == [True, False, True, True, True]
    assert list(fr["AgeGroup"].astype(object).fillna("?")) == ["25-34 ans", "35-44 ans", "Moins de 25 ans", "?",
                                                                 "25-34 ans"]
    assert list(fr["EmploymentGroup"]) == ["Salarié", "Salarié", "Étudiant", "Autre", "Salarié"]
    assert list(fr["RoleGroup"]) == ["Développeur full-stack", "Data et IA", "Étudiant, recherche, enseignement",
                                     "Autre développeur", "Développeur back-end"]
    assert pd.isna(fr.loc[3, "OrgSizeGroup"])  # "I don't know"
    # 61 USD is outside the plausible range and gets no salary group.
    assert list(fr["CompBand"].astype(object).fillna("?")) == ["40 à 60 k$", "60 à 90 k$", "?", "?", "?"]


def test_unknown_answer_of_avoid_question_is_not_counted(survey):
    shares = reticences.reason_shares(survey)
    fr = shares[shares["Zone"] == FRANCE].set_index("reason")
    assert (fr["n_answered"] == 4).all()  # the respondent without an AIAvoid answer is left out


def test_reason_shares_add_up_to_one_and_list_every_reason(survey):
    shares = reticences.reason_shares(survey)
    for zone in population.ZONES:
        part = shares[shares["Zone"] == zone]
        assert len(part) == len(reticences.REASONS)
        assert part["share"].sum() == pytest.approx(1.0)
    fr = shares[shares["Zone"] == FRANCE].set_index("reason")
    assert fr.loc["Raisons morales ou éthiques", "share"] == pytest.approx(0.5)
    assert fr.loc["Raisons morales ou éthiques", "n_reason"] == 2
    assert fr.loc["Autre raison", "share"] == 0
    assert not fr["reliable"].any()  # 4 respondents < MIN_N


def test_wilson_interval():
    low, high = reticences.wilson_interval(50, 100)
    assert low == pytest.approx(0.404, abs=0.001)
    assert high == pytest.approx(0.596, abs=0.001)
    assert reticences.wilson_interval(0, 10)[0] == 0
    assert all(math.isnan(x) for x in reticences.wilson_interval(0, 0))


def test_gap_is_clear():
    def shares_for(fr_k: int, eo_k: int, n: int) -> pd.DataFrame:
        rows = []
        for zone, k in [(FRANCE, fr_k), (WESTERN_EUROPE, eo_k)]:
            low, high = reticences.wilson_interval(k, n)
            rows.append({"Zone": zone, "reason": "x", "share": k / n, "ci_low": low, "ci_high": high})
        return pd.DataFrame(rows)

    assert reticences.gap_is_clear(shares_for(240, 390, 1000), "x")
    assert not reticences.gap_is_clear(shares_for(24, 39, 100), "x")  # same shares, too few respondents


def test_ai_use_by_reason(survey):
    fr = survey[survey["Zone"] == FRANCE]
    table = reticences.ai_use_by_reason(fr).set_index("reason")
    ethics = table.loc["Raisons morales ou éthiques"]
    assert (ethics["n_answered"], ethics["n_using"], ethics["share_using"]) == (2, 1, 0.5)
    assert "Confidentialité ou sécurité" not in table.index  # nobody chose it


def test_respondents_without_ai_select_are_left_out_of_usage(survey):
    eo = survey[survey["Zone"] == WESTERN_EUROPE]
    table = reticences.ai_use_by_reason(eo).set_index("reason")
    assert table.loc[reticences.NOT_AVOIDING_LABEL, "n_answered"] == 1  # Spain did not answer AISelect


def test_filter_respondents(survey):
    assert len(reticences.filter_respondents(survey, {"AgeGroup": []})) == len(survey)
    kept = reticences.filter_respondents(survey, {"AgeGroup": ["25-34 ans"], "EmploymentGroup": ["Salarié"]})
    assert set(kept["Country"]) == {"France", "Germany"}


def test_reason_share_by_profile(survey):
    fr = survey[survey["Zone"] == FRANCE]
    table = reticences.reason_share_by_profile(fr, "Statut d'emploi", "Raisons morales ou éthiques")
    assert list(table["group"]) == ["Salarié", "Étudiant", "Autre"]  # display order, empty group dropped
    assert list(table["share"]) == [0.5, 1.0, 0.0]
    assert list(table["n_answered"]) == [2, 1, 1]


def test_top_avoiding_reason_ignores_not_avoiding(survey):
    shares = reticences.reason_shares(survey)
    assert reticences.top_avoiding_reason(shares, FRANCE)["reason"] == "Raisons morales ou éthiques"


def test_titles_follow_the_data():
    rows = []
    for zone, k in [(FRANCE, 240), (WESTERN_EUROPE, 390)]:
        low, high = reticences.wilson_interval(k, 1000)
        rows.append({"Zone": zone, "reason": reticences.NOT_AVOIDING_LABEL, "share": k / 1000,
                     "ci_low": low, "ci_high": high})
    assert reticences_charts.reasons_title(pd.DataFrame(rows)).startswith("En France, seuls 24\u202f%")  # shared format: narrow no-break space
    for row in rows:
        row["ci_low"], row["ci_high"] = 0.0, 1.0
    assert reticences_charts.reasons_title(pd.DataFrame(rows)).startswith("Pas d'écart net")


def test_figures_build(survey):
    shares = reticences.reason_shares(survey)
    fr = survey[survey["Zone"] == FRANCE]
    figs = [
        reticences_charts.fig_reasons_by_zone(shares),
        reticences_charts.fig_ai_use_by_reason(reticences.ai_use_by_reason(fr), FRANCE),
        reticences_charts.fig_reason_by_profile(
            reticences.reason_share_by_profile(fr, "Âge", reticences.NOT_AVOIDING_LABEL),
            reticences.NOT_AVOIDING_LABEL, "Âge", FRANCE),
    ]
    assert all(len(fig.axes) == 1 for fig in figs)
