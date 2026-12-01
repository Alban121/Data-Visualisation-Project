"""Tests of the main dashboard on a small hand-made table where every result can be counted by hand."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import pytest

from so_app import dashboard, dashboard_charts, population

FR, EO = population.FRANCE, population.WESTERN_EUROPE


@pytest.fixture
def survey():
    rows = [
        # Zone, LLM, agents, cloud
        (FR, "Mistral AI;OpenAI", "Mistral Vibe", "OVHcloud"),
        (FR, "Mistral AI", "Mistral Vibe;Claude Code", "OVHcloud;Amazon Web Services (AWS)"),
        (FR, "OpenAI", None, "Scaleway;Microsoft Azure"),
        (FR, None, "GitHub Copilot", None),
        (EO, "OpenAI", "Claude Code", "Amazon Web Services (AWS)"),
        (EO, "Mistral AI;Anthropic", "Cursor", "OVHcloud;Google Cloud"),
        (EO, "Anthropic", "GitHub Copilot", "Microsoft Azure"),
        (EO, "Google AI", "Claude Code", "Google Cloud"),
    ]
    return pd.DataFrame(rows, columns=["Zone", "LLMHaveWorkedWith", "AICodeAgentHaveWorkedWith",
                                       "CloudPlatHaveWorkedWith"])


def test_france_vs_europe_denominators(survey):
    table = dashboard.france_vs_europe(survey).set_index("solution")
    mistral = table.loc["Mistral AI"]
    assert (mistral["k_fr"], mistral["n_fr"]) == (2, 3)  # the 4th French respondent left the question empty
    assert (mistral["k_eo"], mistral["n_eo"]) == (1, 4)
    assert mistral["ratio"] == pytest.approx((2 / 3) / (1 / 4))
    assert not mistral["clear_gap"]  # far too few respondents for a clear gap
    assert table.loc["Scaleway", "share_eo"] == 0 and pd.isna(table.loc["Scaleway", "ratio"])


def test_alongside_us(survey):
    table = dashboard.alongside_us(survey).set_index("solution")
    assert (table.loc["Mistral AI", "n_users"], table.loc["Mistral AI", "n_with_us"]) == (2, 1)
    assert table.loc["Mistral Vibe", "share_with_us"] == 0.5  # Claude Code counts as American
    assert table.loc["OVHcloud", "share_with_us"] == 0.5
    assert table.loc["Scaleway", "share_with_us"] == 1.0
    assert not table["reliable"].any()


def test_message_follows_the_data(survey):
    text = dashboard.message(survey)
    assert text.startswith("En France,") and "Europe de l'Ouest" in text
    # Here one solution is used alongside an American one by only half of its users: not "le plus souvent".
    assert "pas toujours en complément" in text


def test_axes_point_to_existing_pages():
    root = Path(__file__).resolve().parent.parent
    assert [a.number for a in dashboard.AXES] == [1, 2, 3, 4, 5, 6]
    for axis in dashboard.AXES:
        assert (root / axis.page).exists(), axis.page


@pytest.mark.parametrize("make", [dashboard_charts.fig_france_vs_europe, dashboard_charts.fig_alongside_us])
def test_figures_build(survey, make):
    fig = make(survey)
    assert fig.axes[0].get_title(loc="left")
    plt.close(fig)


def test_distinct_respondents_never_double_count(survey):
    counts = dashboard.distinct_respondents(survey)
    # French respondents 1 and 2 use several French solutions: each is counted once.
    assert counts == {"answered_fr": 4, "answered_eo": 4, "users_fr": 3}
