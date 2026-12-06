"""Generate EDA summary tables and figures from the training flood dataset.

Usage:
    uv run python scripts/03_eda.py \
        --train-data data/processed/flood_train.csv \
        --results-dir results
"""

import os

import click
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

NUMERIC_FEATURES = ["Year", "Lat", "Lon", "Affected", "Injured"]
PALETTE = {"Non-Fatal": "#4C72B0", "Fatal": "#DD8452"}


@click.command()
@click.option(
    "--train-data",
    type=str,
    required=True,
    help="Path to the training set CSV file (flood_train.csv).",
)
@click.option(
    "--results-dir",
    type=str,
    required=True,
    help="Directory where EDA CSV tables and PNG figures will be saved.",
)
def main(train_data: str, results_dir: str) -> None:
    """Compute EDA summary table and save three EDA plots using training data only."""
    os.makedirs(results_dir, exist_ok=True)
    train_df = pd.read_csv(train_data)
    train_df["Outcome"] = train_df["Fatal"].map({0: "Non-Fatal", 1: "Fatal"})

    # Table 1: Numeric feature summary and missingness
    numeric_summary = pd.DataFrame(
        {
            "Missing (%)": (train_df[NUMERIC_FEATURES].isna().mean() * 100).round(2),
            "Min": train_df[NUMERIC_FEATURES].min().round(2),
            "Median": train_df[NUMERIC_FEATURES].median().round(2),
            "Mean": train_df[NUMERIC_FEATURES].mean().round(2),
            "95th Percentile": train_df[NUMERIC_FEATURES].quantile(0.95).round(2),
            "Max": train_df[NUMERIC_FEATURES].max().round(2),
        }
    )
    numeric_summary.index.name = "Feature"
    numeric_summary.to_csv(os.path.join(results_dir, "eda_numeric_summary.csv"))

    sns.set_theme(style="whitegrid", context="notebook", font_scale=1.7)

    # Figure 1: Annual flood fatality rate over time
    yearly = (
        train_df.groupby("Year")["Fatal"]
        .mean()
        .mul(100)
        .reset_index(name="Fatality Rate (%)")
    )
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(
        yearly["Year"],
        yearly["Fatality Rate (%)"],
        color=PALETTE["Fatal"],
        linewidth=2,
    )
    ax.set_xlabel("Year")
    ax.set_ylabel("Fatality Rate (%)")
    ax.set_ylim(0, 105)
    ax.set_title("Annual Flood Fatality Rate Over Time (1900–2025, Training Set)")
    plt.tight_layout()
    fig.savefig(
        os.path.join(results_dir, "eda_fatality_rate_over_time.png"),
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)

    # Figure 2: Top 10 countries by flood event count and outcome
    top_10_names = train_df["Country"].value_counts().head(10).index
    country_counts = (
        train_df[train_df["Country"].isin(top_10_names)]
        .groupby(["Country", "Outcome"])
        .size()
        .unstack(fill_value=0)
        .loc[top_10_names[::-1]]
    )
    fig, ax = plt.subplots(figsize=(15, 10))
    country_counts[["Non-Fatal", "Fatal"]].plot(
        kind="barh",
        stacked=True,
        color=[PALETTE["Non-Fatal"], PALETTE["Fatal"]],
        ax=ax,
    )
    ax.set_xlabel("Number of Recorded Flood Events")
    ax.set_ylabel("Country")
    ax.set_title("Top 10 Countries by Flood Event Count and Outcome (Training Set)")
    ax.legend(title="Flood Outcome")
    plt.tight_layout()
    fig.savefig(
        os.path.join(results_dir, "eda_top10_countries.png"),
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)

    # Figure 3: Reported human impact (Affected & Injured) by outcome
    fig, axes = plt.subplots(1, 2, figsize=(15, 8))
    for ax, col, ylabel in [
        (axes[0], "Affected", "People Affected (log10(count + 1))"),
        (axes[1], "Injured", "People Injured (log10(count + 1))"),
    ]:
        plot_data = train_df[[col, "Outcome"]].dropna().copy()
        plot_data["log_val"] = np.log10(plot_data[col] + 1)
        sns.boxplot(
            data=plot_data,
            x="Outcome",
            y="log_val",
            hue="Outcome",
            palette=PALETTE,
            legend=False,
            fliersize=2,
            ax=ax,
        )
        ax.set_xlabel("Flood Outcome")
        ax.set_ylabel(ylabel)
        ax.set_title(f"{col} by Flood Outcome")

    fig.suptitle(
        "Reported Human Impact by Flood Fatality Outcome (Training Set)", y=1.02
    )
    plt.tight_layout()
    fig.savefig(
        os.path.join(results_dir, "eda_impact_by_outcome.png"),
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)

    click.echo(f"Saved EDA table and 3 figures to {results_dir}")


if __name__ == "__main__":
    main()
