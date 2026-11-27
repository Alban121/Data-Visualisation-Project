"""Tests of the common core on small hand-made tables (no download needed)."""

import pandas as pd
import pytest

from so_app import multiselect, population


@pytest.fixture
def survey():
    return pd.DataFrame(
        {
            "Country": ["France", "France", "France", "Germany", "Brazil"],
            "Tools": ["A;B", "B", None, "A", "A;B"],
            "WorkExp": [1, 4, "12", "Less than 1 year", 30],
        }
    )


def test_add_zone(survey):
    zones = population.add_zone(survey)["Zone"].tolist()
    assert zones[:4] == ["France", "France", "France", "Europe de l'Ouest"]
    assert pd.isna(zones[4])


def test_keep_zones_drops_other_countries(survey):
    assert len(population.keep_zones(survey)) == 4


def test_experience_band_handles_text(survey):
    bands = population.add_experience_band(survey)["ExperienceBand"].astype(object).tolist()
    assert bands[:3] == ["0-2 ans", "3-5 ans", "11-20 ans"]
    assert pd.isna(bands[3])
    assert bands[4] == "21 ans et plus"


def test_share_denominator_is_respondents_who_answered(survey):
    fr = population.keep_zones(survey).query("Zone == 'France'")
    shares = multiselect.share_selecting(fr, "Tools").set_index("option")
    # 2 French respondents answered (the third left the question empty)
    assert shares.loc["B", "n_answered"] == 2
    assert shares.loc["B", "share"] == 1.0
    assert shares.loc["A", "share"] == 0.5


def test_share_by_zone(survey):
    shares = multiselect.share_selecting(population.keep_zones(survey), "Tools", by="Zone")
    eo = shares[shares["Zone"] == "Europe de l'Ouest"].set_index("option")
    assert eo.loc["A", "share"] == 1.0 and eo.loc["A", "n_answered"] == 1


def test_has_option_is_exact(survey):
    assert multiselect.has_option(survey["Tools"], "A").tolist() == [True, False, False, True, True]


def test_count_options(survey):
    assert multiselect.count_options(survey["Tools"]).tolist() == [2, 1, 1, 2]


def test_population_caption_text():
    caption = population.Population("répondants vivant en France", 2026, 3400).caption()
    assert caption == "Population : répondants vivant en France, enquête 2026, n = 3 400 répondants."


def test_population_caption_flags_small_groups():
    assert "fragile" in population.Population("x", 2026, 12).caption()
    assert "fragile" not in population.Population("x", 2026, 400).caption()
