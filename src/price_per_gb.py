"""Step 2: is a GB cheaper in bigger bundles? And what does a daily bundle really cost?

Input:  data/clean/tariffs_2026-11-06.csv  (78 MTN and Orange bundles, 6 Nov 2026)
Output: data/clean/price_per_gb_by_bundle.csv   every bundle with its price per GB
        data/clean/daily_bundle_real_cost.csv   price per GB actually used, for daily bundles
        printed findings

Three questions:
1. Do bigger bundles give a better price per GB?
2. Do MTN and Orange price the same bundle differently?
3. Daily bundles ("1 GB per day for 30 days") reset every night and the unused part is
   lost. What does a GB really cost someone who uses less than the daily allowance?
"""
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"

df = pd.read_csv(CLEAN / "tariffs_2026-11-06.csv")

# --- Remove rows that would distort the comparison --------------------------
# Night bundles only work from midnight to 6am, so they are not the same product.
df["night_only"] = df["note"].fillna("").str.contains("night")
# One Orange price on its own site is very likely a typo (flagged when collected).
df["suspect_price"] = df["note"].fillna("").str.contains("price looks wrong")
# "10000F = 30Gb (1Gb/D)" is really 1 GB per day, so mark it as a daily bundle.
df.loc[df["bundle"].str.contains(r"/D\)", regex=True), "volume_is_daily"] = True
main = df[~df["night_only"] & ~df["suspect_price"]].copy()
main["gb"] = main["total_mb"] / 1024
main["type"] = main["volume_is_daily"].map({True: "daily allowance", False: "one-off volume"})

# --- 1. Size vs price per GB -------------------------------------------------
print("1. PRICE PER GB BY BUNDLE SIZE (one-off volume bundles, day use)")
oneoff = main[~main["volume_is_daily"]]
cheapest = oneoff.loc[oneoff["fcfa_per_gb"].idxmin()]
dearest = oneoff.loc[oneoff["fcfa_per_gb"].idxmax()]
print(f"   Dearest:  {dearest.operator} {dearest.bundle}: {dearest.fcfa_per_gb:,.0f} F per GB")
print(f"   Cheapest: {cheapest.operator} {cheapest.bundle}: {cheapest.fcfa_per_gb:,.0f} F per GB")
print(f"   The smallest bundles cost {dearest.fcfa_per_gb / cheapest.fcfa_per_gb:.0f}x more per GB.")
# Spearman correlation: does price per GB go down as size goes up? (-1 = always, 0 = no link)
# (Rank both columns, then correlate the ranks: same as Spearman, no extra library needed.)
rho = oneoff["gb"].rank().corr(oneoff["fcfa_per_gb"].rank())
print(f"   Size vs price per GB, rank correlation: {rho:.2f} (negative = bigger is cheaper per GB)")

print("\n   Daily-allowance bundles: does a bigger daily allowance cost less per GB?")
daily = main[main["volume_is_daily"]].copy()
daily["gb_per_day"] = (daily["gb"] / daily["validity_days"]).round(2)
for (op, days), g in daily.groupby(["operator", "validity_days"]):
    g = g.sort_values("gb_per_day")
    first, last = g.iloc[0], g.iloc[-1]
    print(f"   {op:6} {days:>2} days: {first.gb_per_day:g} GB/day = {first.fcfa_per_gb:.0f} F/GB"
          f"  ->  {last.gb_per_day:g} GB/day = {last.fcfa_per_gb:.0f} F/GB")

# --- 2. MTN vs Orange --------------------------------------------------------
print("\n2. MTN vs ORANGE: same data and validity, compare prices")
key = ["total_mb", "validity_days", "volume_is_daily"]
pairs = main[main.operator == "MTN"].merge(main[main.operator == "Orange"], on=key, suffixes=("_mtn", "_orange"))
pairs["gap_fcfa"] = pairs["price_fcfa_orange"] - pairs["price_fcfa_mtn"]
same = (pairs["gap_fcfa"] == 0).sum()
print(f"   {len(pairs)} bundles are sold by both. Same price: {same}. "
      f"Different: {len(pairs) - same} (largest gap {pairs['gap_fcfa'].abs().max():,} F).")
print(f"   Average gap: {pairs['gap_fcfa'].abs().div(pairs['price_fcfa_mtn']).mean():.1%} of the price.")

# --- 3. Real cost of daily bundles -------------------------------------------
# If you buy "1 GB per day" but only use 300 MB a day, the other 700 MB vanishes
# at midnight. So the price per GB you actually USE is higher than advertised.
print("\n3. DAILY BUNDLES: PRICE PER GB ACTUALLY USED")
USE_MB_PER_DAY = [300, 500, 1024]  # light, medium, heavy use (assumptions, not measured)
rows = []
for _, b in daily.iterrows():
    allowance_mb = b["total_mb"] / b["validity_days"]
    row = {"operator": b.operator, "bundle": b.bundle, "price_fcfa": b.price_fcfa,
           "advertised_fcfa_per_gb": b.fcfa_per_gb}
    for use in USE_MB_PER_DAY:
        used_gb = min(use, allowance_mb) * b["validity_days"] / 1024
        row[f"real_fcfa_per_gb_at_{use}mb_day"] = round(b.price_fcfa / used_gb)
    rows.append(row)
real = pd.DataFrame(rows)
example = real[real.bundle.str.contains("1Gb/D for 30|1 Go per day for 30", regex=True)].iloc[0]
print(f"   Example, {example.operator} '{example.bundle}' ({example.price_fcfa:,} F):")
print(f"   advertised {example.advertised_fcfa_per_gb} F/GB; someone using 300 MB a day really pays "
      f"{example.real_fcfa_per_gb_at_300mb_day:,} F/GB, 500 MB a day {example.real_fcfa_per_gb_at_500mb_day:,} F/GB.")

# --- Save --------------------------------------------------------------------
cols = ["operator", "family", "bundle", "type", "price_fcfa", "validity_days", "total_mb", "fcfa_per_gb",
        "night_only", "suspect_price"]
df.assign(type=df["volume_is_daily"].map({True: "daily allowance", False: "one-off volume"}))[cols] \
  .sort_values(["operator", "fcfa_per_gb"]).to_csv(CLEAN / "price_per_gb_by_bundle.csv", index=False)
real.to_csv(CLEAN / "daily_bundle_real_cost.csv", index=False)
print("\nSaved price_per_gb_by_bundle.csv and daily_bundle_real_cost.csv in data/clean/")
