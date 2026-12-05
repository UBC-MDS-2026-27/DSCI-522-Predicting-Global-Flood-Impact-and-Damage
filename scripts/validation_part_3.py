"""Data validation checks 10-11 for the Global Flood Impacts Dataset.

10. No anomalous correlations between target and features.
11. No anomalous correlations between features.

These checks must be performed on the training dataset only.
"""

import numpy as np
import pandas as pd
import pandera.pandas as pa
import warnings
from pandera.errors import SchemaErrors


def training_validation_check(df):
    """Validate correlations in the training dataset.

    Args:
        df: The training pandas DataFrame to be validated.

    Returns:
        pd.DataFrame: The validated training DataFrame.

    Raises:
        ValueError: If df is not a pandas DataFrame.
        SchemaErrors: If the data fails Pandera validation.
    """

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Expected df to be a Pandas dataframe")

    # 10: No anomalous feature&target correlations
    # Threshold 0.95 chosen based on EDA on training data.
    # The maximum feature&target correlation is about 0.24.
    def check_target_correlation(df):
        encoded_df = pd.get_dummies(
            df, columns=["Country"], dtype=int
        )
        correlations = encoded_df.corr()["Fatal"].drop("Fatal")

        if correlations.isna().any():
            warnings.warn("Undefined feature&target correlations.")

        valid_correlations = correlations.dropna()
        return (
            not valid_correlations.empty
            and valid_correlations.abs().le(0.95).all()
        )

    # 11: No anomalous feature&feature correlations
    # Threshold 0.95 chosen based on EDA on training data.
    # The maximum feature&feature correlation is about 0.72.
    # Undefined correlations may occur when missing values in.
    def check_feature_correlation(df):
        encoded_df = pd.get_dummies(
            df, columns=["Country"], dtype=int
        )

        correlations = encoded_df.drop(columns=["Fatal"]).corr().to_numpy()

        upper_triangle = correlations[
            np.triu_indices_from(correlations, k=1)
        ]

        if np.isnan(upper_triangle).any():
            warnings.warn("Undefined feature&feature correlations")

        valid_correlations = upper_triangle[~np.isnan(upper_triangle)]

        return (
            valid_correlations.size > 0
            and (np.abs(valid_correlations) <= 0.95).all()
        )

    schema_10_11 = pa.DataFrameSchema(
        checks = [
            pa.Check(
                check_target_correlation,
                error = "Anomalous feature&target correlation."
            ),
            pa.Check(
                check_feature_correlation,
                error = "Anomalous feature&feature correlation."
            )
        ]
    )

    try:
        validated_df = schema_10_11.validate(df, lazy=True)
        return validated_df

    except SchemaErrors as err:
        print("Training dataset failed validation checks 10-11:")
        print(err.failure_cases)
        raise