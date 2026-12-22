"""Pull Cameroon and peer countries out of the two international price files.

Inputs (data/raw/benchmarks/):
  ITU_ICTPriceBaskets_2008-2025.xlsx  - ITU, official price baskets, yearly
  cable_worldwide_mobile_data_pricing.xlsx - Cable.co.uk, average price of 1GB, 2019-2023
Outputs (data/clean/):
  itu_mobile_data_baskets.csv  - long format: country, basket, unit, year, value
  cable_price_per_gb.csv       - long format: country, year, usd_per_gb
"""
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "benchmarks"
CLEAN = ROOT / "data" / "clean"

# Cameroon, its CEMAC neighbours, and large African mobile markets for comparison.
PEERS = ["CMR", "GAB", "COG", "TCD", "CAF", "GNQ", "NGA", "GHA", "CIV", "SEN", "KEN", "RWA"]


def itu():
    d = pd.read_excel(RAW / "ITU_ICTPriceBaskets_2008-2025.xlsx", "economies_2008-2025")
    d = d[d["IsoCode"].isin(PEERS) & d["Code"].str.startswith("i271mb")]
    years = [c for c in d.columns if isinstance(c, int)]
    long = d.melt(id_vars=["IsoCode", "Economy", "Code", "Basket name", "Unit"], value_vars=years,
                  var_name="year", value_name="value").dropna(subset=["value"])
    long.columns = ["iso3", "country", "code", "basket", "unit", "year", "value"]
    long.to_csv(CLEAN / "itu_mobile_data_baskets.csv", index=False)
    return long


def cable():
    d = pd.read_excel(RAW / "cable_worldwide_mobile_data_pricing.xlsx", "Historical Data")
    d = d.iloc[:, :8]
    d.columns = ["iso2", "country", "region", 2023, 2022, 2021, 2020, 2019]
    long = d.melt(id_vars=["iso2", "country", "region"], var_name="year", value_name="usd_per_gb")
    long = long.dropna(subset=["usd_per_gb"])
    long.to_csv(CLEAN / "cable_price_per_gb.csv", index=False)
    return long


if __name__ == "__main__":
    CLEAN.mkdir(parents=True, exist_ok=True)
    i, c = itu(), cable()
    print(f"ITU: {len(i)} rows; Cable: {len(c)} rows")
    print(i[(i.iso3 == "CMR") & (i.code == "i271mb_1GB_GNI")][["year", "value"]].to_string(index=False))
