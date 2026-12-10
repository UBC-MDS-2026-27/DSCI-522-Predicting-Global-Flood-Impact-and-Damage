import pandera.pandas as pa


def missingnesscheck(threshold=0.03):
    """
    Runs a Pandera check on the column which raises
    an error if the column has more than the given
    threshold proportion of missingness.

    Args:
        threshold: the permitted proportion of
        missingness for the column. Default: 0.03

    Returns:
        pa.Check: a check on the threshold of missingness
        which passes if missingness is at or below
        the threshold

    Raises:
        ValueError: Raises when threshold is not between
        0 and 1 inclusive.
        TypeError: Raises when threshold is not a numeric value.
    """
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise TypeError("Expected threshold to be a number between 0 and 1 inclusive.")

    if not 0 <= threshold <= 1:
        raise ValueError("Expected a threshold between 0 and 1 inclusive")

    return pa.Check(
        lambda s: s.isna().mean() <= threshold,
        ignore_na=False,
        error=f"Missingness needs to be <={threshold}",
    )
