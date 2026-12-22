"""Step 3: is mobile data affordable in Cameroon, compared with its neighbours?

Measure: the ITU price of a data basket as a % of average monthly income
(GNI per capita / 12). The UN Broadband Commission target is that entry-level
mobile broadband should cost under 2% of monthly income.

Input:  data/clean/itu_mobile_data_baskets.csv  (ITU ICT Price Baskets, Cameroon + 11 peers)
Output: data/clean/affordability_peers.csv      one row per country, latest years
        data/clean/affordability_cameroon.csv   Cameroon's trend, every basket
        printed findings

Caveats (say them in the write-up):
- GNI per capita is an AVERAGE income. Most people earn less than the average,
  so for a typical person the real share is higher than these numbers.
- ITU picks the cheapest plan that meets each basket (usually valid 30 days).
  A change in the % can come from prices, from income, or from the exchange rate.
- ITU changed its baskets over time (1.5 GB to 2 GB to 5 GB), so only compare
  the same basket across years.
"""
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
TARGET = 2.0  # % of monthly income

NAMES = {"CMR": "Cameroon", "GAB": "Gabon", "COG": "Congo", "TCD": "Chad", "CAF": "Central African Rep.",
         "GNQ": "Equatorial Guinea", "NGA": "Nigeria", "GHA": "Ghana", "CIV": "Côte d'Ivoire",
         "SEN": "Senegal", "KEN": "Kenya", "RWA": "Rwanda"}
CEMAC = {"CMR", "GAB", "COG", "TCD", "CAF", "GNQ"}  # Cameroon's customs and currency union

itu = pd.read_csv(CLEAN / "itu_mobile_data_baskets.csv")
share = itu[itu["unit"] == "GNIpc"].copy()  # % of monthly income
usd = itu[itu["unit"] == "USD"].copy()

# The baskets we compare (code prefix -> short label).
BASKETS = {"i271mb_1GB_": "1 GB", "i271mb_2GB_": "2 GB", "i271mb_5GB_": "5 GB", "i271mb_10GB_": "10 GB"}


def basket_label(code):
    # Codes end in "_GNI", "_PPP" or "$" (US dollars), e.g. "i271mb_1GB_GNI", "i271mb_1GB$".
    # Match "i271mb_1GB" followed by "_" or "$", so "i271mb_1GB5_GNI" (1.5 GB) is not taken for 1 GB.
    for prefix, label in BASKETS.items():
        stem = prefix.rstrip("_")
        if code.startswith(stem + "_") or code == stem + "$":
            return label
    return None


share["basket_short"] = share["code"].map(basket_label)
usd["basket_short"] = usd["code"].map(basket_label)
share = share.dropna(subset=["basket_short"])
usd = usd.dropna(subset=["basket_short"])

# --- Peer table: latest year for each basket ----------------------------------
rows = []
for iso, name in NAMES.items():
    row = {"iso3": iso, "country": name, "cemac": iso in CEMAC}
    for label, year in [("1 GB", 2025), ("1 GB", 2024), ("2 GB", 2024), ("5 GB", 2025)]:
        s = share[(share.iso3 == iso) & (share.basket_short == label) & (share.year == year)]["value"]
        u = usd[(usd.iso3 == iso) & (usd.basket_short == label) & (usd.year == year)]["value"]
        row[f"{label} {year} % income"] = round(s.iloc[0], 2) if len(s) else None
        row[f"{label} {year} USD"] = round(u.iloc[0], 2) if len(u) else None
    rows.append(row)
peers = pd.DataFrame(rows).sort_values("1 GB 2025 % income")
peers.to_csv(CLEAN / "affordability_peers.csv", index=False)

print(f"1. 1 GB OF DATA AS % OF MONTHLY INCOME, 2025 (target: under {TARGET:g}%)")
for _, r in peers.iterrows():
    v = r["1 GB 2025 % income"]
    if pd.isna(v):
        continue
    flag = "MEETS target" if v < TARGET else "above target"
    star = " <-- Cameroon" if r.iso3 == "CMR" else ""
    price = r["1 GB 2025 USD"]
    price = f"${price:.2f}" if pd.notna(price) else "  n/a"
    print(f"   {r.country:22} {v:6.2f}%   {price:>6}   {flag}{star}")
ranked = peers.dropna(subset=["1 GB 2025 % income"]).reset_index(drop=True)
pos = ranked.index[ranked.iso3 == "CMR"][0] + 1
print(f"   Cameroon ranks {pos} of {len(ranked)} (1 = most affordable).")
cemac = ranked[ranked.cemac]
print(f"   Inside CEMAC: {list(cemac.country).index('Cameroon') + 1} of {len(cemac)}.")

# --- Cameroon trend -----------------------------------------------------------
cmr = share[share.iso3 == "CMR"].pivot_table(index="basket_short", columns="year", values="value").round(2)
cmr_usd = usd[usd.iso3 == "CMR"].pivot_table(index="basket_short", columns="year", values="value").round(2)
cmr.to_csv(CLEAN / "affordability_cameroon.csv")
print("\n2. CAMEROON OVER TIME: % of monthly income (same basket across years)")
print(cmr.to_string())
print("\n   Same baskets in US dollars:")
print(cmr_usd.to_string())
