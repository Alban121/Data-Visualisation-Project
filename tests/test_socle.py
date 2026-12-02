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
    assert zones[:4] == ["France", "France", "France", "Western Europe"]
    assert pd.isna(zones[4])


def test_keep_zones_drops_other_countries(survey):
    assert len(population.keep_zones(survey)) == 4


def test_experience_band_handles_text(survey):
    bands = population.add_experience_band(survey)["ExperienceBand"].astype(object).tolist()
    assert bands[:3] == ["0-2 years", "3-5 years", "11-20 years"]
    assert pd.isna(bands[3])
    assert bands[4] == "21 years or more"


def test_share_denominator_is_respondents_who_answered(survey):
    fr = population.keep_zones(survey).query("Zone == 'France'")
    shares = multiselect.share_selecting(fr, "Tools").set_index("option")
    # 2 French respondents answered (the third left the question empty)
    assert shares.loc["B", "n_answered"] == 2
    assert shares.loc["B", "share"] == 1.0
    assert shares.loc["A", "share"] == 0.5


def test_share_by_zone(survey):
    shares = multiselect.share_selecting(population.keep_zones(survey), "Tools", by="Zone")
    eo = shares[shares["Zone"] == "Western Europe"].set_index("option")
    assert eo.loc["A", "share"] == 1.0 and eo.loc["A", "n_answered"] == 1


def test_has_option_is_exact(survey):
    assert multiselect.has_option(survey["Tools"], "A").tolist() == [True, False, False, True, True]


def test_count_options(survey):
    assert multiselect.count_options(survey["Tools"]).tolist() == [2, 1, 1, 2]


def test_population_caption_text():
    caption = population.Population("respondents living in France", 2026, 3400).caption()
    assert caption == "Population: respondents living in France, 2026 survey, n = 3,400 respondents."


def test_population_caption_flags_small_groups():
    assert "fragile" in population.Population("x", 2026, 12).caption()
    assert "fragile" not in population.Population("x", 2026, 400).caption()


def test_wilson_interval():
    from so_app.stats import wilson_interval
    low, high = wilson_interval(50, 418)
    assert round(low, 3) == 0.092 and round(high, 3) == 0.154
    assert wilson_interval(0, 20)[0] == 0.0 and wilson_interval(20, 20)[1] == 1.0
    assert all(x != x for x in wilson_interval(0, 0))  # nan when nobody answered


def test_intervals_overlap():
    from so_app.stats import intervals_overlap
    assert intervals_overlap((0.1, 0.3), (0.2, 0.4))
    assert not intervals_overlap((0.09, 0.15), (0.035, 0.048))


def test_style_formats():
    from so_app.style import pct, ratio
    assert pct(0.123, 1) == "12.3%" and pct(float("nan")) == "–"
    assert ratio(2.517) == "2.5"


def test_org_size_groups_and_filter():
    df = pd.DataFrame({"OrgSize": ["Less than 20 employees", "10,000 or more employees", None],
                       "Group": ["a", "b", None]})
    groups = df["OrgSize"].map(population.ORG_SIZE_GROUPS)
    assert groups.tolist()[:2] == ["Fewer than 100 employees", "1,000 employees or more"]
    assert set(population.ORG_SIZE_GROUPS.values()) == set(population.ORG_SIZE_ORDER)
    assert len(population.filter_by_selections(df, {"Group": []})) == 3  # empty = everyone, unknown kept
    assert len(population.filter_by_selections(df, {"Group": ["a"]})) == 1
