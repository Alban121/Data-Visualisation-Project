"""Tests of the download step used by get_data.py and by the app on its first launch (no network)."""

import get_data
from so_app import data


def fake_download(calls):
    def download(url, target):
        calls.append(url)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("col\n1\n")
    return download


def test_app_files_are_known_to_get_data():
    # The app asks get_data.fetch for the files that so_app.data reads: the names must match.
    for year, names in data.SURVEY_FILES.items():
        assert set(names) <= set(get_data.FILES[year])


def test_fetch_downloads_only_missing_requested_files(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(get_data, "download", fake_download(calls))
    (tmp_path / "2025").mkdir()
    (tmp_path / "2025" / "results.csv").write_text("already here")

    new = get_data.fetch(2025, names=data.SURVEY_FILES[2025], data_dir=tmp_path, log=lambda _m: None)

    assert [p.name for p in new] == ["schema.csv"]
    assert calls == [f"{get_data.BASE_URL}/2025/schema.csv"]  # no PDF, no second copy of results.csv
    assert (tmp_path / "2025" / "results.csv").read_text() == "already here"


def test_fetch_then_load_survey(tmp_path, monkeypatch):
    monkeypatch.setattr(get_data, "download", fake_download([]))
    get_data.fetch(2026, names=data.SURVEY_FILES[2026], data_dir=tmp_path, log=lambda _m: None)
    assert len(data.load_survey(2026, data_dir=tmp_path)) == 1


def test_fetch_force_downloads_again(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(get_data, "download", fake_download(calls))
    get_data.fetch(2026, data_dir=tmp_path, log=lambda _m: None)
    get_data.fetch(2026, data_dir=tmp_path, log=lambda _m: None)
    assert len(calls) == 2
    get_data.fetch(2026, data_dir=tmp_path, force=True, log=lambda _m: None)
    assert len(calls) == 4
