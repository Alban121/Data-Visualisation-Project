import pandas as pd
import pytest

from so_app.microsoft import FAMILIES, co_usage_shares, filter_experience, usage_shares
from so_app.population import FRANCE, WESTERN_EUROPE


def test_usage_counts_exact_labels_and_distinguishes_zero_from_no_answers():
    family = FAMILIES["Web technologies"]
    survey = pd.DataFrame({
        "Zone": [FRANCE] * 4 + [WESTERN_EUROPE],
        family.columns[2025]: ["ASP.NET", " ASP.NET Core ; Django;Django", "HTMX", " ", None],
    })

    results = usage_shares(survey, family, 2025).set_index(["Zone", "option"])

    assert results.loc[(FRANCE, "ASP.NET Core"), "share"] == pytest.approx(1 / 3)
    assert results.loc[(FRANCE, "Django"), "n_selecting"] == 1
    assert results.loc[(FRANCE, "FastAPI"), "share"] == 0
    assert results.loc[(WESTERN_EUROPE, "FastAPI"), "n_answered"] == 0
    assert pd.isna(results.loc[(WESTERN_EUROPE, "FastAPI"), "share"])


def test_co_usage_partitions_all_respondents_who_answered_the_question():
    family = FAMILIES["Databases"]
    survey = pd.DataFrame({
        "Zone": [FRANCE] * 5 + [WESTERN_EUROPE],
        family.columns[2026]: [
            "Microsoft SQL Server;PostgreSQL", "Microsoft SQL Server;MariaDB", "PostgreSQL",
            "MariaDB", None, "PostgreSQL",
        ],
    })

    shares = co_usage_shares(survey, family, "PostgreSQL", 2026).set_index(["Zone", "option"])

    assert shares.loc[FRANCE, "n_selecting"].to_dict() == {
        "Both": 1, "Microsoft SQL Server only": 1, "PostgreSQL only": 1, "Neither": 1,
    }
    assert shares.loc[FRANCE, "n_answered"].eq(4).all()
    assert shares.loc[FRANCE, "share"].sum() == 1
    assert shares.loc[(WESTERN_EUROPE, "PostgreSQL only"), "share"] == 1


def test_experience_filter_includes_unknown_experience_until_a_band_is_selected():
    survey = pd.DataFrame({"ExperienceBand": ["0-2 years", "6-10 years", None]})

    assert len(filter_experience(survey, [])) == 3
    assert filter_experience(survey, ["6-10 years"]).index.tolist() == [1]
