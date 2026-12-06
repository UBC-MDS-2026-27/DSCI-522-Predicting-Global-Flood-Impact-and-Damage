"""Download the raw Global Flood Impacts Database Excel file from a URL.
Usage:
uv run python scripts/01_download_data.py \
--url <data_url> \
--write-to data/raw/Aggregated_Flood_Data.xlsx
"""

import os
from urllib.request import urlretrieve
import click

import pandas as pd
import pandera.pandas as pa
from pandera.errors import SchemaErrors

# This code addresses the first 6 points on the data validation checklist. Comments within
# will point towards what box on the list they address, in the form of #X: ...
# These initial checks just do a basic verification of the data - script 02
# will revisit these checks in more detail to ensure cleaning worked right.

# 4: For our full data set, our target columns has missing values in ~1.21% of inputs. In our feature
# columns, 'affected' has the most missingness of ~2.17% - given the size of our dataset, we still
# consider this to be a valuable feature, and given that 'acceptable missingness' is pretty arbitrary,
# we can use these two as guidelines to set a 3% acceptable missingness for the rest of the columns.


# The 'injured' column is the exception - with ~9.5% missingness, it has substantially less data
# compared to the other columns, but our previous EDA showed it to be an invaluable variable
# to predict fatalities, so we check it with a relaxed missingness 15% instead of the 3% default.
def missingnesscheck(threshold=0.03):
    """Checks missingness of a column vs. a given threshold.
    Args: threshold: missingness threshold, default 3%.
    Returns: Error if missingness threshold is exceeded.
    """
    return pa.Check(
        lambda s: s.isna().mean() <= threshold,
        ignore_na=False,
        error=f"Missingness needs to be <={threshold}",
    )


def import_validation_check(filepath: str, target_sheet="Aggregated"):
    """Verifies that downloaded data is read correctly.

        Function to verify the content and structure of the columns
        we'll be using to create our model. To be run immediately
        after (or within the same) script that downloads the data.

        Tests that the data is an .xlsx file that can be read correctly,
        that important columns are not too empty, and that there are
        no duplicate or empty rows.

        More stringent requirements on the form and cleanliness of
        data will be imposed after processing.

    Args:
        filepath: path to the raw data to be checked.
        target_sheet: excel sheet to be read. Default is 'Aggregated'

    Returns:
        pd.DataFrame: The validated DataFrame if all checks pass.

    Raises:
        ValueError: if filepath is not a string or doesn't point to an .xlsx file.
        SchemaErrors: if the data fails Pandera validation.

    """
    if not isinstance(filepath, str):
        raise ValueError("Filepath expected a string")
    if not filepath.endswith(".xlsx"):  # 1: checking data file format here
        raise ValueError("Filepath expected an .xlsx file")

    try:
        df = pd.read_excel(filepath, sheet_name=target_sheet)
    except Exception as e:
        print(f"Error reading data: {e}")
        raise

    schema_1_6 = pa.DataFrameSchema(
        {  # 2: all col names used in processing are checked here,
            # These checks are revisted in more depth
            # for the cleaned data script.
            "ID": pa.Column(
                int
            ),  # ID is not used in our processing but we need it to verify uniqueness
            "Year": pa.Column(checks=missingnesscheck(), nullable=True),
            "Lat": pa.Column(checks=missingnesscheck(), nullable=True),
            "Lon": pa.Column(checks=missingnesscheck(), nullable=True),
            "Country": pa.Column(checks=missingnesscheck(), nullable=True),
            "Affected": pa.Column(checks=missingnesscheck(), nullable=True),
            "Injured": pa.Column(
                checks=missingnesscheck(threshold=0.15), nullable=True
            ),  # missingness check laxed, as per the foreword
            "Fatalities": pa.Column(checks=missingnesscheck(), nullable=True),
        },
        unique=["ID"],
        report_duplicates="exclude_first",  # 6: Duplicate rows are checked for here
        checks=pa.Check(
            lambda df: ~df[
                [
                    "Year",
                    "Lat",
                    "Lon",
                    "Country",
                    "Affected",
                    "Injured",
                    "Fatalities",
                ]  # Correct column names checked for here again
            ]
            .isna()
            .all(axis=1),  # 3: empty rows are checked for here
            ignore_na=False,
            error="Empty rows found.",
        ),
    )

    try:
        validated_df = schema_1_6.validate(df, lazy=True)
        return validated_df
    except SchemaErrors as err:
        print("Downloaded data failed validation:")
        print(err.failure_cases)
        raise


@click.command()
@click.option(
    "--url",
    type=str,
    required=True,
    help="URL of the raw Excel dataset to download.",
)
@click.option(
    "--write-to",
    type=str,
    required=True,
    help="Local file path where the downloaded file will be saved.",
)
def main(url: str, write_to: str) -> None:
    """Download a file from URL and save it to WRITE_TO."""
    out_dir = os.path.dirname(write_to)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    urlretrieve(url, write_to)

    import_validation_check(write_to)

    click.echo(f"Downloaded validated dataset to {write_to}")


if __name__ == "__main__":
    main()
