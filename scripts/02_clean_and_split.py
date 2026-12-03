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

NUMERIC_FEATURES = ["Year", "Lat", "Lon", "Affected", "Injured"]
CATEGORICAL_FEATURES = ["Country"]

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
    feature_cols = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    cleaned_df = df[feature_cols + ["Fatal"]]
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