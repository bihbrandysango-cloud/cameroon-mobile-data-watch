"""Official tariffs from the regulator (ART) compared with the Nov 2026 website snapshot.

Why: the archived web pages left a gap in Orange's prices (2016-2026), and a scraped
page is weaker evidence than the regulator's own published tariff list. ART publishes
"Tarifs comparés" lists every year. The figures below were copied by hand from two of
them, with the page number, so anyone can check each row against the PDF:

  ART 2018 = "Offres internet mobile, 4e trimestre 2018"  (art.cm, data/raw/official/art_tariffs_internet_2018-12.pdf)
  ART 2023 = "Offres internet 2e partie, TC 2023"          (art.cm, data/raw/official/art_tariffs_internet_2023_part2.pdf)
  Web 2026 = data/clean/tariffs_2026-11-06.csv (operators' own websites, 6 Nov 2026)

Output: data/clean/official_tariffs.csv and printed findings.
"""
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"

# operator, bundle, price F CFA, validity days, MB in 2018 (ART p.4-5), 2023 (ART p.5-7), 2026 (web)
ROWS = [
    ("MTN", "Surf Day 100", 100, 1, 100, 100, 100),
    ("MTN", "Surf Day 250", 250, 1, 250, 250, 250),
    ("MTN", "Surf Day 500", 500, 1, 600, 600, 600),
    ("MTN", "Surf Day 1000", 1000, 1, 2048, 2048, 2048),
    ("MTN", "Surf Week 700", 700, 7, 200, 200, 200),
    ("MTN", "Surf Week 3000", 3000, 7, 3072, 3072, 3072),
    ("MTN", "Surf Month 2000", 2000, 30, 1229, 1229, 1229),
    ("MTN", "Surf Month 4000", 4000, 30, 3072, 3072, 3072),
    ("MTN", "Surf Month 8000", 8000, 30, 9421, 9421, 9421),
    # Orange 2018 base volumes carried a "volume alloué doublé" (volume doubled) bonus
    # on the ART list; by 2023 the doubled volume had become the standard volume.
    ("Orange", "Jour 100", 100, 1, 50, 100, 100),
    ("Orange", "Jour 250", 250, 1, 125, 250, 250),
    ("Orange", "Jour 500", 500, 1, 300, 600, 600),
    ("Orange", "Jour 1000", 1000, 1, 1024, 2048, 2048),
    ("Orange", "Mois 2000", 2000, 30, 600, 1200, 1200),
    ("Orange", "Mois 4000", 4000, 30, 1536, 3072, 3072),
    ("Orange", "Mois 8000", 8000, 30, 4710, 9421, 9421),
    ("Orange", "Night (30 nights)", 2040, 30, 3072, 3072, 3072),
]

# Out-of-bundle data (charged to main credit when no bundle is active).
OUT_OF_BUNDLE = [
    # operator, year, rule as published, F CFA per GB (computed; 1 GB = 1,048,576 KB)
    ("MTN", 2018, "0.005 F/KB by default (0.02 F/KB on some plans)", round(0.005 * 1048576)),
    ("Orange", 2018, "6 F for the first 100 KB, then 0.6 F per 10 KB", round(0.06 * 1048576)),
    ("MTN", 2023, "Blocked by default; if unblocked 0.005 F/KB or 76.57 F per 15 min", round(0.005 * 1048576)),
    ("Orange", 2023, "No out-of-bundle billing", 0),
    ("CAMTEL", 2023, "No access after the bundle ends", 0),
]


def main():
    df = pd.DataFrame(ROWS, columns=["operator", "bundle", "price_fcfa", "validity_days", "mb_2018", "mb_2023", "mb_2026"])
    for y in (2018, 2023, 2026):
        df[f"fcfa_per_gb_{y}"] = (df["price_fcfa"] / (df[f"mb_{y}"] / 1024)).round()
    df.to_csv(CLEAN / "official_tariffs.csv", index=False)

    print("1. SAME PRICE, VOLUME IN MB: ART 2018 -> ART 2023 -> websites Nov 2026")
    print(df[["operator", "bundle", "price_fcfa", "mb_2018", "mb_2023", "mb_2026"]].to_string(index=False))
    for op in ["MTN", "Orange"]:
        d = df[df.operator == op]
        same = (d.mb_2018 == d.mb_2026).sum()
        print(f"   {op}: {same} of {len(d)} bundles have the same volume in 2018 and 2026; "
              f"{(d.mb_2023 == d.mb_2026).sum()} of {len(d)} unchanged since 2023.")

    print("\n2. OUT-OF-BUNDLE DATA (charged to main credit)")
    for op, year, rule, per_gb in OUT_OF_BUNDLE:
        cost = f"{per_gb:,} F per GB" if per_gb else "nothing charged"
        print(f"   {op:6} {year}: {rule}  ->  {cost}")
    print("   Compare: the dearest MTN bundle in 2026 is 3,584 F per GB; the 2 GB daily bundle is 500 F per GB.")

    print("\n3. STATE OPERATOR CAMTEL, ART 2023 (p.6), 30-day daily-allowance bundles")
    camtel = pd.DataFrame([("BLUE GO S", 2000, 9 * 1024), ("BLUE GO M", 5000, 25.5 * 1024), ("BLUE GO L", 10000, 60 * 1024)],
                          columns=["bundle", "price_fcfa", "mb"])
    camtel["fcfa_per_gb"] = (camtel.price_fcfa / (camtel.mb / 1024)).round()
    print(camtel.to_string(index=False))
    # Compare like with like: daily allowance vs daily allowance (Nov 2026 web prices).
    print("   Like for like: MTN Giga Surf 300 MB/day for 30 days costs 3,750 F (427 F per GB);")
    print("   CAMTEL's 300 MB/day for 30 days costs 2,000 F (222 F per GB), 47% less.")
    print("   CAMTEL's network is far smaller, so the price gap is not the whole comparison.")


if __name__ == "__main__":
    main()
