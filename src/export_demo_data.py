"""Export the bundle list used by the website's live demo (data bill checker).

Same cleaning as price_per_gb.py: night-only bundles and the one Orange price that
looks wrong are left out, and "(1Gb/D)" bundles are treated as daily allowances.

Run:     python src/export_demo_data.py
Output:  docs/demo_bundles.json
"""
import json
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
SNAPSHOT = "2026-11-06"
AVG_MONTHLY_INCOME_FCFA = 87_000  # 2,000 F / 2.29% (ITU 2025, cheapest 1 GB = 2.29% of monthly GNI per person)


def main():
    df = pd.read_csv(ROOT / "data" / "clean" / f"tariffs_{SNAPSHOT}.csv")
    note = df["note"].fillna("")
    df = df[~note.str.contains("night only") & ~note.str.contains("price looks wrong")].copy()
    df.loc[df["bundle"].str.contains(r"/D\)", regex=True), "volume_is_daily"] = True

    bundles, seen = [], set()
    for r in df.itertuples():
        daily = bool(r.volume_is_daily)
        key = (r.operator, int(r.price_fcfa), int(r.validity_days), daily, int(r.total_mb))
        if key in seen:  # same offer listed twice under two names (MTN Classic and Giga Surf)
            continue
        seen.add(key)
        bundles.append({
            "op": r.operator,
            "name": r.bundle,
            "price": int(r.price_fcfa),
            "days": int(r.validity_days),
            "daily": daily,
            # for daily-allowance bundles, MB per day; otherwise the whole volume
            "mb": round(r.total_mb / r.validity_days) if daily else int(r.total_mb),
        })
    out = {"snapshot": SNAPSHOT, "avg_monthly_income": AVG_MONTHLY_INCOME_FCFA, "bundles": bundles}
    path = ROOT / "docs" / "demo_bundles.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(bundles)} bundles -> {path}")


if __name__ == "__main__":
    main()
