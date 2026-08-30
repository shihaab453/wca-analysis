"""Loaders for the WCA TSV database export."""

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def _export_dir() -> Path:
    matches = sorted(RAW_DIR.glob("WCA_export_*.tsv"))
    if not matches:
        raise FileNotFoundError(
            f"No WCA_export_*.tsv directory found in {RAW_DIR}. "
            "Download the export from https://www.worldcubeassociation.org/export/results "
            "and extract it into data/raw/."
        )
    return matches[-1]


def _load(table_name: str, id_columns: tuple[str, ...] = (), **kwargs) -> pd.DataFrame:
    """Read a table, forcing known ID columns to str.

    Several export files (e.g. ranks_single, ranks_average) are large enough
    that pandas infers dtypes per chunk. Columns like `event_id` mix purely
    numeric-looking values (333) with alphanumeric ones (333bf) across
    chunks, so without an explicit dtype pandas silently produces an object
    column containing a mix of real `int` and `str` values — string filters
    like `df["event_id"] == "333"` then miss every row parsed as `int`.
    """
    path = _export_dir() / f"WCA_export_{table_name}.tsv"
    dtype = {col: str for col in id_columns}
    return pd.read_csv(path, sep="\t", dtype=dtype, **kwargs)


def load_persons() -> pd.DataFrame:
    """WCA competitors: name, gender, wca_id, sub_id, country_id.

    Some competitors have multiple rows sharing one `wca_id` (`sub_id` > 1) —
    the WCA keeps a row per name/country-representation change, e.g. legal
    name changes or switching which country they compete for. Analyses that
    want "one row per competitor" (counting competitors, joining on wca_id)
    should use their current representation, so this keeps only the
    highest-`sub_id` row per `wca_id` — their most recent name/country.
    """
    persons = _load("persons", id_columns=("wca_id", "country_id"))
    return persons.sort_values("sub_id").drop_duplicates("wca_id", keep="last")


def load_results(**kwargs) -> pd.DataFrame:
    """One row per competitor+event+round+competition result.

    Large file (~600MB) — pass pandas read_csv kwargs (e.g. usecols, nrows)
    to cut it down when you don't need every column/row.
    """
    return _load(
        "results",
        id_columns=(
            "competition_id",
            "round_type_id",
            "event_id",
            "person_id",
            "format_id",
            "person_country_id",
        ),
        **kwargs,
    )


def load_ranks_single() -> pd.DataFrame:
    """Each competitor's best single per event, with world/continent/country rank."""
    return _load("ranks_single", id_columns=("person_id", "event_id"))


def load_ranks_average() -> pd.DataFrame:
    """Each competitor's best average per event, with world/continent/country rank."""
    return _load("ranks_average", id_columns=("person_id", "event_id"))


def load_competitions() -> pd.DataFrame:
    """WCA competitions: location, organizers, date fields (year/month/day)."""
    return _load("competitions", id_columns=("id", "country_id"))


def load_countries() -> pd.DataFrame:
    """Countries: id, iso2, name, continent_id."""
    return _load("countries", id_columns=("id", "iso2", "continent_id"))


def load_continents() -> pd.DataFrame:
    """Continents: id, name, record_name."""
    return _load("continents", id_columns=("id",))


def load_events() -> pd.DataFrame:
    """WCA events: id (e.g. '333'), format, name, rank (display order)."""
    return _load("events", id_columns=("id",))


def load_championships() -> pd.DataFrame:
    """Championship competitions: id, competition_id, championship_type."""
    return _load("championships", id_columns=("id", "competition_id"))
