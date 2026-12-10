import pandas as pd

NUMERIC_FEATURES = ["Year", "Lat", "Lon", "Affected", "Injured"]
CATEGORICAL_FEATURES = ["Country"]
REQUIRED_COLUMNS = NUMERIC_FEATURES + CATEGORICAL_FEATURES + ["Fatalities"]


def clean_flood_data(
    df, country_corrections: dict[str, str] | None = None, min_year=1900, max_year=2026
):
    """Filter raw flood records, standardize country names, and build binary target.

    Filters observations to ``[min_year, max_year]``, drops rows with missing
    ``Fatalities``, creates the binary ``Fatal`` target (1 if ``Fatalities >= 1``
    else 0), strips whitespace and applies optional spelling corrections to
    ``Country``, and returns the selected feature columns plus ``Fatal``.

    Parameters
    ----------
    df : pd.DataFrame
        Non-empty raw flood DataFrame containing ``REQUIRED_COLUMNS``.
    country_corrections : dict[str, str] or None, optional
        Mapping of misspelled country names to standardized names.
    min_year : int, default=1900
        Minimum valid event year (inclusive).
    max_year : int, default=2026
        Maximum valid event year (inclusive).

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame with columns ``Year``, ``Lat``, ``Lon``, ``Affected``,
        ``Injured``, ``Country``, and ``Fatal``.

    Raises
    ------
    TypeError
        If ``df`` is not a pandas DataFrame or ``country_corrections`` is not a
        dict or None.
    ValueError
        If ``df`` is empty, required columns are missing, or ``min_year > max_year``.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame.")
    if df.empty:
        raise ValueError("df must not be empty.")
    if country_corrections is not None and not isinstance(country_corrections, dict):
        raise TypeError("country_corrections must be a dictionary or None.")
    if min_year > max_year:
        raise ValueError("min_year must be less than or equal to max_year.")

    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    cleaned = (
        df[df["Year"].between(min_year, max_year)].dropna(subset=["Fatalities"]).copy()
    )
    cleaned["Fatal"] = (cleaned["Fatalities"] >= 1).astype(int)
    cleaned["Country"] = cleaned["Country"].str.strip()
    if country_corrections:
        cleaned["Country"] = cleaned["Country"].replace(country_corrections)

    feature_cols = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    return cleaned[feature_cols + ["Fatal"]]
