import pandas as pd
from pandas.api.types import is_bool_dtype, is_numeric_dtype


def summarize_numeric_features(df, columns):
    """Return missingness (%) and summary stats for selected numeric columns.

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame.
    columns : list of str
        Numeric column names in df to summarize.

    Returns
    -------
    pd.DataFrame
        Summary table indexed by Feature, rounded to 2 decimal places.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame.")
    if df.empty:
        raise ValueError("df must not be empty.")
    if isinstance(columns, str) or len(columns) == 0:
        raise ValueError("columns must be a non-empty sequence of column names.")

    missing_cols = [col for col in columns if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Columns not found in DataFrame: {missing_cols}")

    non_numeric_cols = [
        col
        for col in columns
        if not is_numeric_dtype(df[col]) or is_bool_dtype(df[col])
    ]
    if non_numeric_cols:
        raise TypeError(f"Columns must be numeric: {non_numeric_cols}")

    col_list = list(columns)
    summary = pd.DataFrame(
        {
            "Missing (%)": (df[col_list].isna().mean() * 100).round(2),
            "Min": df[col_list].min().round(2),
            "Median": df[col_list].median().round(2),
            "Mean": df[col_list].mean().round(2),
            "95th Percentile": df[col_list].quantile(0.95).round(2),
            "Max": df[col_list].max().round(2),
        }
    )
    summary.index.name = "Feature"
    return summary
