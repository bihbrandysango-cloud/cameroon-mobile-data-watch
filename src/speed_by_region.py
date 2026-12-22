"""Step 4: how fast is mobile internet in Cameroon, by quarter and by region?

Input:  data/raw/ookla/cmr_mobile_<year>q<q>.parquet   Ookla speed-test tiles in a box around Cameroon
        data/raw/boundaries/geoBoundaries-CMR-ADM1_simplified.geojson   Cameroon's 10 regions
Output: data/clean/speed_by_quarter.csv          national, one row per quarter
        data/clean/speed_by_region_quarter.csv   one row per region per quarter

Method:
1. Keep only tiles whose centre falls inside one of Cameroon's 10 regions
   (the box also covers strips of Nigeria, Chad, CAR, Congo, Gabon, Eq. Guinea).
2. Weight each tile by its number of tests, so a busy tile counts more than a
   tile with one test.
3. Report the weighted MEDIAN download speed (the middle test: half are faster,
   half slower). Averages get pulled up by a few very fast tests; the median doesn't.

Caveats: all networks together (no MTN vs Orange split); people run speed tests
when they choose to, often when the connection feels slow, so this is not a
random sample; credit "Speedtest by Ookla Global Fixed and Mobile Network
Performance Map Tiles" (CC BY-NC-SA 4.0).
"""
import json
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
OOKLA = ROOT / "data" / "raw" / "ookla"
REGIONS_FILE = ROOT / "data" / "raw" / "boundaries" / "geoBoundaries-CMR-ADM1_simplified.geojson"
CLEAN = ROOT / "data" / "clean"


# --- Point in polygon, by hand ------------------------------------------------
def inside(lon, lat, ring):
    """Ray casting: draw a line from the point to the right and count how many
    border edges it crosses. Odd = inside, even = outside."""
    crossings = 0
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        if (y1 > lat) != (y2 > lat):                       # edge spans the point's latitude
            x_cross = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
            if x_cross > lon:                              # crossing is to the right
                crossings += 1
    return crossings % 2 == 1


def load_regions():
    """List of (region name, outer ring, bounding box). The box is a quick
    pre-check: if a point is outside the box, skip the slower ring test."""
    regions = []
    for f in json.loads(REGIONS_FILE.read_text(encoding="utf-8"))["features"]:
        geom = f["geometry"]
        polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
        for poly in polys:
            ring = poly[0]  # outer border; these regions have no holes
            xs, ys = [p[0] for p in ring], [p[1] for p in ring]
            regions.append((f["properties"]["shapeName"], ring, (min(xs), max(xs), min(ys), max(ys))))
    return regions


def region_of(lon, lat, regions):
    for name, ring, (x0, x1, y0, y1) in regions:
        if x0 <= lon <= x1 and y0 <= lat <= y1 and inside(lon, lat, ring):
            return name
    return None  # outside Cameroon


def weighted_median(values, weights):
    """Sort by value, then walk up until half of all tests are counted."""
    d = pd.DataFrame({"v": values, "w": weights}).sort_values("v")
    cum = d["w"].cumsum()
    return d.loc[cum >= d["w"].sum() / 2, "v"].iloc[0]


def summarise(g):
    return pd.Series({
        "tiles": len(g),
        "tests": int(g["tests"].sum()),
        "median_download_mbps": round(weighted_median(g["avg_d_kbps"], g["tests"]) / 1000, 1),
        "median_upload_mbps": round(weighted_median(g["avg_u_kbps"], g["tests"]) / 1000, 1),
        "median_latency_ms": int(weighted_median(g["avg_lat_ms"], g["tests"])),
        "share_tests_under_5mbps": round(g.loc[g["avg_d_kbps"] < 5000, "tests"].sum() / g["tests"].sum(), 3),
    })


def main():
    regions = load_regions()
    tiles = pd.concat(pd.read_parquet(p) for p in sorted(OOKLA.glob("cmr_mobile_*.parquet")))
    tiles["region"] = [region_of(lo, la, regions) for lo, la in zip(tiles["lon"], tiles["lat"])]
    total = len(tiles)
    tiles = tiles.dropna(subset=["region"])
    print(f"{total} tiles in the box, {len(tiles)} inside Cameroon ({total - len(tiles)} dropped as neighbours).")

    tiles["period"] = tiles["year"].astype(str) + " Q" + tiles["quarter"].astype(str)
    national = tiles.groupby("period").apply(summarise, include_groups=False).reset_index()
    by_region = tiles.groupby(["region", "period"]).apply(summarise, include_groups=False).reset_index()
    national.to_csv(CLEAN / "speed_by_quarter.csv", index=False)
    by_region.to_csv(CLEAN / "speed_by_region_quarter.csv", index=False)

    print("\n1. NATIONAL, BY QUARTER (median of all tests)")
    print(national.to_string(index=False))

    first, last = national["period"].iloc[0], national["period"].iloc[-1]
    print(f"\n2. BY REGION: median download, {first} vs {last}")
    pivot = by_region.pivot(index="region", columns="period", values="median_download_mbps")
    tests = by_region[by_region.period == last].set_index("region")["tests"]
    out = pd.DataFrame({first: pivot[first], last: pivot[last], f"tests {last}": tests}).sort_values(last)
    print(out.to_string())

    # Around the 30 Oct 2026 boycott: Q3 2026 (Jul-Sep) is the last full quarter before it.
    print("\nNote: Q4 2026 (Oct-Dec, the boycott quarter) was not published when the data was fetched.")


if __name__ == "__main__":
    main()
