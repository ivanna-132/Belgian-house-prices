"""
Download the raw data from Statbel (the Belgian statistical office) and
convert it into the two clean CSV files used in this project:

  data/statbel_prices_by_region_quarterly.csv
      Number of sales and median / 1st quartile / 3rd quartile price for
      houses and apartments, per region (Flanders, Wallonia, Brussels),
      per quarter, 2010 Q1 - 2026 Q2.

  data/statbel_cpi_quarterly.csv
      Consumer price index (base year 2013 = 100), monthly values averaged
      per quarter.

The CSV files are already included in the repository, so you only need this
script if you want to rebuild them from the original sources.

Usage (from the repository root):
    pip install -r requirements.txt
    python src/download_data.py
"""
import io
import zipfile
from pathlib import Path

import pandas as pd
import requests

DATA = Path(__file__).resolve().parents[1] / "data"
DATA.mkdir(exist_ok=True)

PRICES_URL = (
    "https://statbel.fgov.be/sites/default/files/files/documents/"
    "Bouwen%20%26%20wonen/2.1%20Vastgoedprijzen/NM/"
    "FR_immo_statbel_trimestre_par_region.xlsx"
)
CPI_URL = (
    "https://statbel.fgov.be/sites/default/files/files/opendata/"
    "Consumptieprijsindex%20en%20gezondheidsindex/CPI%20All%20base%20years.zip"
)
REGION_NAMES = {
    "REGION FLAMANDE": "Flanders",
    "REGION WALLONNE": "Wallonia",
    "REGION DE BRUXELLES-CAPITALE": "Brussels",
}


def download(url: str) -> bytes:
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    return r.content


def build_prices() -> pd.DataFrame:
    # The Excel sheet has 3 header rows; data starts on row 4.
    # Columns: A refnis, B region, C year, D quarter,
    #          F-I all houses (n, median, Q1, Q3), U-X apartments (n, median, Q1, Q3).
    # Region and year are only filled in on the first row of each block,
    # so we forward-fill them.
    raw = pd.read_excel(io.BytesIO(download(PRICES_URL)), header=None,
                        skiprows=3, dtype=str)
    cols = {1: "region", 2: "year", 3: "quarter",
            5: "house_n", 6: "house_median", 7: "house_q1", 8: "house_q3",
            20: "apt_n", 21: "apt_median", 22: "apt_q1", 23: "apt_q3"}
    df = raw[list(cols)].rename(columns=cols)
    df[["region", "year"]] = df[["region", "year"]].ffill()
    df = df[df["quarter"].notna()].copy()
    df["region"] = df["region"].str.strip().map(REGION_NAMES)
    for c in list(cols.values())[1:]:
        if c != "quarter":
            df[c] = pd.to_numeric(df[c]).round().astype(int)
    return df.reset_index(drop=True)


def build_cpi(years: range) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(download(CPI_URL))) as z:
        name = z.namelist()[0]
        cpi = pd.read_csv(z.open(name), sep="|", na_values=".")
    cpi = cpi[(cpi["NM_BASE_YR"] == 2013) & cpi["NM_YR"].isin(years)]
    cpi["quarter"] = "Q" + ((cpi["NM_MTH"] - 1) // 3 + 1).astype(str)
    q = (cpi.groupby(["NM_YR", "quarter"])["MS_CPI_IDX"].mean().round(3)
            .reset_index().rename(columns={"NM_YR": "year", "MS_CPI_IDX": "cpi"}))
    return q


if __name__ == "__main__":
    prices = build_prices()
    prices.to_csv(DATA / "statbel_prices_by_region_quarterly.csv", index=False)
    print(f"Prices: {len(prices)} rows")

    years = range(int(prices["year"].min()), int(prices["year"].max()) + 1)
    cpi = build_cpi(years)
    # keep only the quarters for which we also have house prices
    keys = prices[["year", "quarter"]].drop_duplicates().astype({"year": int})
    cpi = keys.merge(cpi, on=["year", "quarter"], how="left")
    cpi.to_csv(DATA / "statbel_cpi_quarterly.csv", index=False)
    print(f"CPI: {len(cpi)} rows")
