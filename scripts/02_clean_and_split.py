"""Clean the Aggregated flood dataset and create a stratified train/test split.
Usage: uv run python scripts/02_clean_and_split.py \
--raw-data data/raw/Aggregated_Flood_Data.xlsx \
--out-dir data/processed \
--seed 522
"""

import os
import click
import pandas as pd
from sklearn.model_selection import train_test_split

import pandera.pandas as pa
from pandera.errors import SchemaErrors
from validation_part_2 import cleaned_validation_check_2


# 4: Same as in script 01.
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


def cleaned_validation_check_1(df):
    """Verifies that cleaned data is correctly formatted and usable.

        Function to verify the content and structure of the columns
        we'll be using to create our model, post-cleaning. To be run
        AFTER (or within the same) script that cleans the data.

        Identical checks as import_validation_check, but verifies that
        dates, longitudes, latitudes, affected and fatalities are
        not invalid numbers.

    Args:
        df: post cleaning dataframe whose content needs to be
        validated.

    Returns:
        pd.DataFrame: The validated DataFrame if all checks pass.

    Raises:
        ValueError: if df is not a Pandas dataframe.
        SchemaErrors: if the data fails Pandera validation.

    """

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Expected df to be a Pandas dataframe")

    schema_1_6 = pa.DataFrameSchema(
        {  # 5: Correct data types are checked for
            # in these lines, as they weren't in
            # the first script.
            "Year": pa.Column(
                int,
                checks=[
                    missingnesscheck(),
                    pa.Check.between(1000, 2027),
                ],
                nullable=True,
            ),
            "Lat": pa.Column(
                float,
                checks=[
                    missingnesscheck(),
                    pa.Check.between(-90, 90),
                ],
                nullable=True,
            ),
            "Lon": pa.Column(
                float,
                checks=[
                    missingnesscheck(),
                    pa.Check.between(-180, 180),
                ],
                nullable=True,
            ),
            "Country": pa.Column(str, checks=[missingnesscheck()], nullable=True),
            "Affected": pa.Column(
                float, checks=[missingnesscheck(), pa.Check.ge(0)], nullable=True
            ),
            "Injured": pa.Column(
                float,
                checks=[
                    missingnesscheck(
                        threshold=0.15
                    ),  # again, missingness check laxed as per script 01's notes
                    pa.Check.ge(0),
                ],
                nullable=True,
            ),
            "Fatal": pa.Column(
                int,
                checks=[  # This check will always pass since this column
                    missingnesscheck(),  # will have been just defined as binary in cleaning -
                    pa.Check.isin([0, 1]),  # but it is good to verify everything is in
                ],  # order anyway.
                nullable=False,
            ),
        },
        checks=pa.Check(
            lambda df: ~df[
                [
                    "Year",
                    "Lat",
                    "Lon",
                    "Country",
                    "Affected",
                    "Injured",
                    "Fatal",
                ]  # Correct column names checked for
            ]
            .isna()
            .all(axis=1),  # here again w/ new 'Fatal' column.
            ignore_na=False,
            error="Empty rows found.",
        ),
    )

    try:
        validated_df = schema_1_6.validate(df, lazy=True)
        return validated_df
    except SchemaErrors as err:
        print("Cleaned dataset failed validation:")
        print(err.failure_cases)
        raise


NUMERIC_FEATURES = ["Year", "Lat", "Lon", "Affected", "Injured"]
CATEGORICAL_FEATURES = ["Country"]
COUNTRY_CORRECTIONS = {
    "El Saldavor": "El Salvador",
    "El Savador": "El Salvador",
    "Sychelles": "Seychelles",
    "Moroco": "Morocco",
    "Columbia": "Colombia",
    "Phillipines": "Philippines",
    "Philipines": "Philippines",
    "Phillippines": "Philippines",
    "Guatamala": "Guatemala",
    "Zimbawe": "Zimbabwe",
    "Moldava": "Moldova",
    "Bangaldesh": "Bangladesh",
    "Bangledesh": "Bangladesh",
    "Boliva": "Bolivia",
    "Bosnia and Herzogovina": "Bosnia and Herzegovina",
    "Bosnia-Herzegovenia": "Bosnia and Herzegovina",
    "Burkino Faso": "Burkina Faso",
    "Kazahkstan": "Kazakhstan",
    "Madascar": "Madagascar",
    "Malayasia": "Malaysia",
    "Myanamar": "Myanmar",
    "Papua New Gunea": "Papua New Guinea",
    "Unitd Kingdom": "United Kingdom",
    "United Arab Emerates": "United Arab Emirates",
    "Venezulea": "Venezuela",
    "Cote D'Iavoir": "Côte d'Ivoire",
    "CÃ´te dâ€™Ivoire": "Côte d'Ivoire",
    "USA.": "USA",
    "Uruguay,": "Uruguay",
}


@click.command()
@click.option(
    "--raw-data",
    type=str,
    required=True,
    help="Path to the raw Aggregated_Flood_Data.xlsx file.",
)
@click.option(
    "--out-dir",
    type=str,
    required=True,
    help="Directory where flood_train.csv and flood_test.csv will be saved.",
)
@click.option(
    "--test-size",
    type=float,
    default=0.2,
    show_default=True,
    help="Proportion of rows reserved for the held-out test set.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for reproducible stratified splitting.",
)
def main(raw_data: str, out_dir: str, test_size: float, seed: int) -> None:
    """Clean raw flood data and write stratified train and test CSV files."""
    df = pd.read_excel(raw_data, sheet_name="Aggregated")
    df = df[df["Year"].between(1900, 2026)].dropna(subset=["Fatalities"]).copy()
    df["Fatal"] = (df["Fatalities"] >= 1).astype(int)
    df["Country"] = df["Country"].str.strip()
    df["Country"] = df["Country"].replace(COUNTRY_CORRECTIONS)
    feature_cols = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    cleaned_df = df[feature_cols + ["Fatal"]]

    cleaned_df = cleaned_validation_check_1(cleaned_df)
    cleaned_df = cleaned_validation_check_2(cleaned_df)

    train_df, test_df = train_test_split(
        cleaned_df,
        test_size=test_size,
        stratify=cleaned_df["Fatal"],
        random_state=seed,
    )
    os.makedirs(out_dir, exist_ok=True)
    train_path = os.path.join(out_dir, "flood_train.csv")
    test_path = os.path.join(out_dir, "flood_test.csv")
    train_df.to_csv(train_path, index=False)
    test_df.to_csv(test_path, index=False)
    click.echo(f"Saved train set ({train_df.shape}) to {train_path}")
    click.echo(f"Saved test set ({test_df.shape}) to {test_path}")


if __name__ == "__main__":
    main()
