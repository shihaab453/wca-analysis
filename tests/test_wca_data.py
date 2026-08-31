"""Tests for src/wca_data.py.

These tests never touch the real WCA export in data/raw/ (it's 1.5GB and
gitignored, so it doesn't exist in CI). Instead, each test builds a tiny
fake export folder in a temp directory and points the loader at it by
monkeypatching RAW_DIR, then checks that the loaders behave correctly
against known input.
"""

import pandas as pd
import pytest

import src.wca_data as wca_data


def write_tsv(path, header, rows):
    """Write a minimal tab-separated file: header is a list of column
    names, rows is a list of lists of values (already stringified)."""
    lines = ["\t".join(header)]
    lines.extend("\t".join(str(v) for v in row) for row in rows)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


@pytest.fixture
def fake_export(tmp_path, monkeypatch):
    """Point wca_data at an empty fake export folder under a temp dir."""
    export_dir = tmp_path / "WCA_export_test.tsv"
    export_dir.mkdir()
    monkeypatch.setattr(wca_data, "RAW_DIR", tmp_path)
    return export_dir


def test_export_dir_raises_helpful_error_when_no_export_present(tmp_path, monkeypatch):
    monkeypatch.setattr(wca_data, "RAW_DIR", tmp_path)  # empty, no WCA_export_* folder
    with pytest.raises(FileNotFoundError, match="No WCA_export_"):
        wca_data.load_persons()


def test_load_persons_keeps_only_the_most_recent_row_per_competitor(fake_export):
    # 2015DOEX01 changed country between sub_id 1 and 2 (e.g. a real
    # representation change, not just a name update) -- load_persons()
    # should return their current (highest sub_id) row only.
    write_tsv(
        fake_export / "WCA_export_persons.tsv",
        ["name", "gender", "wca_id", "sub_id", "country_id"],
        [
            ["Old Name", "m", "2015DOEX01", 1, "USA"],
            ["New Name", "m", "2015DOEX01", 2, "Canada"],
            ["Solo Person", "f", "2016ABCD01", 1, "Brazil"],
        ],
    )

    persons = wca_data.load_persons()

    assert len(persons) == 2  # deduplicated, not 3 raw rows
    row = persons.set_index("wca_id").loc["2015DOEX01"]
    assert row["name"] == "New Name"
    assert row["country_id"] == "Canada"


def test_load_persons_ids_are_strings(fake_export):
    write_tsv(
        fake_export / "WCA_export_persons.tsv",
        ["name", "gender", "wca_id", "sub_id", "country_id"],
        [["Someone", "o", "2020ABCD01", 1, "Poland"]],
    )

    persons = wca_data.load_persons()

    # pandas' exact dtype label for dtype=str varies by version (plain
    # "object" vs. its newer dedicated StringDtype), so check the actual
    # guarantee that matters: values come back as real Python str.
    assert isinstance(persons["wca_id"].iloc[0], str)


def test_load_ranks_single_event_id_is_always_a_string(fake_export):
    # All-numeric-looking event_id values (e.g. "333") are the important
    # case: with no other row to make the column look alphanumeric, pandas
    # would naturally infer this as int64 *without* the explicit dtype
    # override in _load(). This test would fail if that override were ever
    # removed, which is what actually caused the real bug on the full
    # dataset (where event_id mixes numeric-looking ids like "333" with
    # alphanumeric ones like "333bf" across the file).
    write_tsv(
        fake_export / "WCA_export_ranks_single.tsv",
        ["best", "person_id", "event_id", "world_rank", "continent_rank", "country_rank"],
        [
            [276, "2015DOEX01", 333, 1, 1, 1],
            [900, "2016ABCD01", 444, 1, 1, 1],
        ],
    )

    ranks = wca_data.load_ranks_single()

    assert ranks["event_id"].map(type).eq(str).all()


def test_load_ranks_single_string_filter_catches_every_matching_row(fake_export):
    # The practical consequence of the bug above: filtering with
    # `df["event_id"] == "333"` would silently match nothing at all if
    # event_id had been parsed as int64 instead of str, undercounting
    # results for that event.
    write_tsv(
        fake_export / "WCA_export_ranks_single.tsv",
        ["best", "person_id", "event_id", "world_rank", "continent_rank", "country_rank"],
        [
            [276, "2015DOEX01", 333, 1, 1, 1],
            [305, "2016ABCD01", 333, 2, 1, 1],
            [900, "2017EFGH01", 444, 1, 1, 1],
        ],
    )

    ranks = wca_data.load_ranks_single()
    matched = ranks[ranks["event_id"] == "333"]

    assert len(matched) == 2


def test_export_dir_picks_the_export_folder(tmp_path, monkeypatch):
    (tmp_path / "WCA_export_20260101T000000Z.tsv").mkdir()
    monkeypatch.setattr(wca_data, "RAW_DIR", tmp_path)

    export_dir = wca_data._export_dir()

    assert export_dir.name == "WCA_export_20260101T000000Z.tsv"
