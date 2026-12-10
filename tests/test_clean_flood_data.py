import pandas as pd
import pytest

from src.clean_flood_data import clean_flood_data


def _sample_df():
    return pd.DataFrame(
        {
            "Year": [1850, 1950, 2010, 2020, 2050],
            "Lat": [10.0, 20.0, 30.0, 40.0, 50.0],
            "Lon": [-70.0, -60.0, -50.0, -40.0, -30.0],
            "Affected": [100.0, 200.0, 0.0, 50.0, 10.0],
            "Injured": [0.0, 5.0, 0.0, 2.0, 0.0],
            "Country": ["Spain", " Columbia ", "Brazil", "USA.", "France"],
            "Fatalities": [5.0, 0.0, None, 3.0, 1.0],
            "ExtraCol": ["drop", "me", "please", "now", "ok"],
        }
    )


def test_clean_flood_data_filters_years_and_drops_na_fatalities():
    """Normal case 1: keeps valid years with non-null fatalities and binary target."""
    result = clean_flood_data(_sample_df())
    assert list(result.columns) == [
        "Year",
        "Lat",
        "Lon",
        "Affected",
        "Injured",
        "Country",
        "Fatal",
    ]
    assert len(result) == 2
    assert result["Year"].tolist() == [1950, 2020]
    assert result["Fatal"].tolist() == [0, 1]


def test_clean_flood_data_strips_and_corrects_country_names():
    """Normal case 2: strips whitespace and applies country spelling corrections."""
    corrections = {"Columbia": "Colombia", "USA.": "USA"}
    result = clean_flood_data(_sample_df(), country_corrections=corrections)
    assert result["Country"].tolist() == ["Colombia", "USA"]


def test_clean_flood_data_boundary_years_and_all_filtered():
    """Edge case: inclusive boundary years (1900, 2026) and zero surviving rows."""
    boundary_df = pd.DataFrame(
        {
            "Year": [1900, 2026],
            "Lat": [0.0, 1.0],
            "Lon": [0.0, 1.0],
            "Affected": [0.0, 10.0],
            "Injured": [0.0, 0.0],
            "Country": ["Peru", "Chile"],
            "Fatalities": [0.0, 1.0],
        }
    )
    result = clean_flood_data(boundary_df)
    assert len(result) == 2
    assert result["Fatal"].tolist() == [0, 1]

    empty_after_filter = clean_flood_data(boundary_df, min_year=2027, max_year=2030)
    assert empty_after_filter.empty


def test_clean_flood_data_invalid_type_raises_type_error():
    """Error case 1: non-DataFrame input raises TypeError."""
    with pytest.raises(TypeError, match="pandas DataFrame"):
        clean_flood_data({"Year": [2020]})


def test_clean_flood_data_missing_columns_or_bad_bounds_raises_value_error():
    """Error case 2: missing columns, empty DataFrame, or inverted year bounds."""
    with pytest.raises(ValueError, match="Missing required columns"):
        clean_flood_data(pd.DataFrame({"Year": [2020]}))

    with pytest.raises(ValueError, match="must not be empty"):
        clean_flood_data(pd.DataFrame())

    with pytest.raises(ValueError, match="min_year"):
        clean_flood_data(_sample_df(), min_year=2025, max_year=2000)
