"""Tests of axis 1 (generative AI) on a small hand-made table (no download needed)."""

import matplotlib

matplotlib.use("Agg")

import pandas as pd  # noqa: E402
import pytest  # noqa: E402

from so_app import llm, llm_charts, population  # noqa: E402

FR, EO = population.FRANCE, population.WESTERN_EUROPE


@pytest.fixture
def survey():
    # 5 respondents in France, 4 in Western Europe, 1 elsewhere (dropped by keep_zones).
    df = pd.DataFrame(
        {
            "Country": ["France"] * 5 + ["Germany", "Spain", "Italy", "Belgium", "Brazil"],
            llm.USED: [
                "Mistral AI;OpenAI",     # FR: Mistral with an American vendor, keeps Mistral
                "Mistral AI",            # FR: Mistral alone, drops it
                "OpenAI;Anthropic",      # FR: no Mistral, wants to try it
                "Anthropic",             # FR: no Mistral, did not answer "wanted"
                None,                    # FR: did not answer
                "Mistral AI;DeepSeek",   # EO: Mistral with a non-American vendor only
                "OpenAI",                # EO
                "OpenAI;Anthropic",      # EO
                "Anthropic",             # EO
                "Mistral AI",            # Brazil
            ],
            llm.WANTED: [
                "Mistral AI;Anthropic",
                "Anthropic",
                "Mistral AI",
                None,
                "Mistral AI",
                "DeepSeek",
                "OpenAI",
                "Anthropic",
                "Anthropic",
                "Mistral AI",
            ],
            "WorkExp": [1, 4, 12, 25, 3, 8, 1, 15, 30, 2],
        }
    )
    return population.add_experience_band(population.keep_zones(df))


def test_usage_denominators_are_per_question(survey):
    usage = llm.usage_and_intent(survey, vendors=[llm.FRENCH_VENDOR]).set_index("Zone")
    # France: 4 answered "used" (2 cite Mistral), 4 answered "wanted" (3 cite Mistral).
    assert usage.loc[FR, "n_used_answered"] == 4
    assert usage.loc[FR, "used_share"] == pytest.approx(2 / 4)
    assert usage.loc[FR, "n_wanted_answered"] == 4
    assert usage.loc[FR, "wanted_share"] == pytest.approx(3 / 4)
    # Western Europe: 1 of 4. The Brazilian respondent is not counted.
    assert usage.loc[EO, "used_share"] == pytest.approx(1 / 4)


def test_usage_keeps_every_pair_even_when_a_zone_is_empty(survey):
    only_france = survey[survey["Zone"] == FR]
    usage = llm.usage_and_intent(only_france, vendors=["Mistral AI", "OpenAI"])
    assert len(usage) == 4
    assert (usage.loc[usage["Zone"] == EO, "used_share"] == 0).all()


def test_loyalty_uses_respondents_who_answered_both(survey):
    table = llm.loyalty(survey, [llm.FRENCH_VENDOR]).set_index("Zone")
    fr = table.loc[FR]
    # Answered both in France: respondents 1, 2, 3. Users of Mistral: 1 and 2, only 1 keeps it.
    assert fr["n_users"] == 2
    assert fr["retention"] == pytest.approx(1 / 2)
    # Non-user who answered both: respondent 3, who wants Mistral.
    assert fr["n_non_users"] == 1
    assert fr["attraction"] == pytest.approx(1.0)
    assert not fr["reliable"]


def test_loyalty_matches_survey_admired_definition(survey):
    # LLMAdmired is published as "used AND wanted": retention * users must give that count.
    table = llm.loyalty(survey, ["Anthropic"]).set_index("Zone")
    assert table.loc[EO, "n_keep"] == 2  # Italy and Belgium used Anthropic and want it again
    assert table.loc[EO, "n_users"] == 2


def test_alongside_us_vendors(survey):
    table = llm.alongside_us_vendors(survey).set_index("Zone")
    fr, eo = table.loc[FR], table.loc[EO]
    assert fr["n_users"] == 2
    assert fr["share_with_us"] == pytest.approx(0.5)
    assert fr["share_alone"] == pytest.approx(0.5)
    assert eo["n_other_only"] == 1
    assert fr["share_with_us"] + fr["share_other_only"] + fr["share_alone"] == pytest.approx(1.0)


def test_filter_by_experience(survey):
    assert len(llm.filter_respondents(survey, [])) == len(survey)
    kept = llm.filter_respondents(survey, ["0-2 years"])
    assert set(kept["ExperienceBand"].astype(object)) == {"0-2 years"}


def test_wilson_interval():
    low, high = llm.wilson_interval(137, 419)
    assert low < 137 / 419 < high
    assert llm.wilson_interval(0, 10)[0] == 0.0
    assert all(pd.isna(v) for v in llm.wilson_interval(0, 0))


def test_gap_title_does_not_claim_a_ratio_on_tiny_samples(survey):
    usage = llm.usage_and_intent(survey, vendors=[llm.FRENCH_VENDOR]).set_index("Zone")
    assert "no clear gap" in llm_charts.gap_title(usage, llm.FRENCH_VENDOR)


def test_figures_build_without_error(survey):
    for fig in (
        llm_charts.fig_france_vs_europe(survey),
        llm_charts.fig_used_vs_wanted(survey),
        llm_charts.fig_loyalty(survey),
        llm_charts.fig_alongside_us(survey),
    ):
        assert fig.axes
        matplotlib.pyplot.close(fig)
