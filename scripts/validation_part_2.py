"""Data validation checks 7-9 for the Global Flood Impacts Dataset.

7. No outlier or anomalous values.
8. Correct category levels.
9. Target variable follows expected distribution.
"""

import numpy as np
import pandas as pd
import pandera.pandas as pa
from pandera.errors import SchemaErrors

# Known spelling, punctuation, and encoding errors identified during EDA.
# ChatGPT assisted in identifying country name inconsistencies.

INVALID_COUNTRY_NAMES = {
    "El Saldavor",
    "El Savador",
    "Sychelles",
    "Moroco",
    "Columbia",
    "Phillipines",
    "Philipines",
    "Phillippines",
    "Guatamala",
    "Zimbawe",
    "Moldava",
    "Bangaldesh",
    "Bangledesh",
    "Boliva",
    "Bosnia and Herzogovina",
    "Bosnia-Herzegovenia",
    "Burkino Faso",
    "Kazahkstan",
    "Madascar",
    "Malayasia",
    "Myanamar",
    "Papua New Gunea",
    "Unitd Kingdom",
    "United Arab Emerates",
    "Venezulea",
    "Cote D'Iavoir",
    "CÃ´te dâ€™Ivoire",
    "USA.",
    "Uruguay,",
}


def cleaned_validation_check_2(df):
    """Validate anomalous values and target range in the cleaned dataset.

    Args:
        df: The cleaned pandas DataFrame to be validated.

    Returns:
        pd.DataFrame: The validated DataFrame if all checks pass.

    Raises:
        ValueError: If df is not a pandas DataFrame.
        SchemaErrors: If the data fails Pandera validation.
    """

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Expected df to be a Pandas dataframe")

    schema_7_9 = pa.DataFrameSchema(
        {
            # 7: No outlier or anomalous values
            "Year": pa.Column(
                int, checks=[pa.Check.between(1900, 2026)], nullable=True
            ),
            "Lat": pa.Column(float, checks=[pa.Check.between(-90, 90)], nullable=True),
            "Lon": pa.Column(
                float, checks=[pa.Check.between(-180, 180)], nullable=True
            ),
            "Affected": pa.Column(
                float,
                checks=[
                    pa.Check.ge(0),
                    pa.Check(lambda s: np.isfinite(s)),
                    pa.Check(
                        lambda s: s <= 5200000,
                        raise_warning=True,
                        error="Unusual high affected population",
                    ),
                ],
                nullable=True,
            ),
            "Injured": pa.Column(
                float,
                checks=[
                    pa.Check.ge(0),
                    pa.Check(lambda s: np.isfinite(s)),
                    pa.Check(
                        lambda s: s <= 1200,
                        raise_warning=True,
                        error="Unusual high injured population",
                    ),
                ],
                nullable=True,
            ),
            # 8: Correct category levels
            "Country": pa.Column(
                str,
                checks=[
                    pa.Check(lambda s: s.str.strip() != ""),
                    pa.Check(lambda s: s == s.str.strip()),
                    pa.Check(lambda s: s.nunique() > 1),
                    pa.Check(
                        lambda s: ~s.isin(INVALID_COUNTRY_NAMES),
                        error="Known invalid country names detected.",
                    ),
                ],
                nullable=True,
            ),
            "Fatal": pa.Column(
                int,
                checks=[
                    pa.Check.isin([0, 1]),
                    pa.Check(lambda s: s.nunique() == 2),
                    # 9: Expected target distribution
                    # By EDA, we find the reference dataset contains 129,721 observations,
                    # including 22,264 fatal events (17.16%).
                    # Hence, a range of 10% to 25% allows for reasonable variation.
                    pa.Check(
                        lambda s: 0.10 <= s.mean() <= 0.25,
                        error="Unexpected proportion of fatal events.",
                    ),
                ],
                nullable=False,
            ),
        }
    )

    try:
        validated_df = schema_7_9.validate(df, lazy=True)
        return validated_df

    except SchemaErrors as err:
        print("Cleaned dataset failed validation checks 7-9:")
        print(err.failure_cases)
        raise
