"""Download the raw Global Flood Impacts Database Excel file from a URL.
Usage:
uv run python scripts/01_download_data.py \
--url <data_url> \
--write-to data/raw/Aggregated_Flood_Data.xlsx
"""
import os
from urllib.request import urlretrieve
import click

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
    click.echo(f"Downloaded dataset to {write_to}")

if __name__ == "__main__":
    main()