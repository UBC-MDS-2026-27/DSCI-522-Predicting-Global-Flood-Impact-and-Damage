import pandas as pd
import pytest

from src.missingnesscheck import missingnesscheck

def test_full_column():
    """
    A column with no missing values should pass the check.
    """
    series = pd.Series([1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    assert missingnesscheck()(series).check_passed


def test_missing_col():
    """
    A column with >threshold missing values should fail.
    """
    series = pd.Series([1, 1, 1, 1, 1, None, None, None, None, None])
    assert not missingnesscheck(threshold = 0.2)(series).check_passed


def test_error_case():
    """
    A threshold outside the range of [0, 1] should error.
    """
    with pytest.raises(ValueError):
        missingnesscheck(threshold = 99)

def test_high_and_low():
    """
    Missingness at 0 and 1 should pass if the threshold is set appropriately.
    """
    series = pd.Series([None])
    assert missingnesscheck(threshold = 1)(series).check_passed

    series = pd.Series([1])
    assert missingnesscheck(threshold = 0)(series).check_passed


def test_edge_case():
    """
    A column with missingness exactly equal to the threshold should pass.
    """
    series = pd.Series([1, 1, 1, 1, None])
    assert missingnesscheck(threshold = 0.2)(series).check_passed