import numpy as np
import pandas as pd
import pytest
from src.summarize_numeric_features import summarize_numeric_features

NORMAL_COMPLETE_DF = pd.DataFrame(
    {"a": [1, 2, 3, 4, 5], "b": [10.0, 20.0, 30.0, 40.0, 50.0]}
)
NORMAL_MISSING_DF = pd.DataFrame({"x": [10.0, 20.0, np.nan, 30.0]})
EDGE_SINGLE_ROW_DF = pd.DataFrame({"val": [42.5]})


def test_complete_numeric_dataframe():
    """Normal case: clean numeric DataFrame with no missing values."""
    result = summarize_numeric_features(NORMAL_COMPLETE_DF, ["a", "b"])

    assert result.index.name == "Feature"
    assert list(result.index) == ["a", "b"]
    assert result.loc["a", "Missing (%)"] == 0.0
    assert result.loc["a", "Min"] == 1.0
    assert result.loc["a", "Median"] == 3.0
    assert result.loc["a", "Mean"] == 3.0
    assert result.loc["a", "Max"] == 5.0
    assert result.loc["b", "Mean"] == 30.0


def test_numeric_dataframe_with_missing_values():
    """Normal case: missing values reflected in Missing (%) and ignored in stats."""
    result = summarize_numeric_features(NORMAL_MISSING_DF, ["x"])

    assert result.loc["x", "Missing (%)"] == 25.0
    assert result.loc["x", "Min"] == 10.0
    assert result.loc["x", "Median"] == 20.0
    assert result.loc["x", "Mean"] == 20.0
    assert result.loc["x", "Max"] == 30.0


def test_single_row_edge_case():
    """Edge case: single-row DataFrame has equal min, median, mean, p95, and max."""
    result = summarize_numeric_features(EDGE_SINGLE_ROW_DF, ["val"])

    assert result.loc["val", "Missing (%)"] == 0.0
    for col in ["Min", "Median", "Mean", "95th Percentile", "Max"]:
        assert result.loc["val", col] == 42.5


def test_invalid_input_raises_error():
    """Error case: non-DataFrame input raises TypeError."""
    with pytest.raises(TypeError):
        summarize_numeric_features({"a": [1, 2]}, ["a"])
