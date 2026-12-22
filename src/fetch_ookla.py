"""Keep the Cameroon part of Ookla's open mobile speed-test data, by quarter.

Ookla publishes speed-test results worldwide as ~600 m map tiles, every quarter
(CC BY-NC-SA 4.0; credit "Speedtest by Ookla Global Fixed and Mobile Network
Performance Map Tiles"). Results are for all networks together, not per operator.

Each quarter's world file is ~180 MB; DuckDB reads only the needed columns and
keeps tiles inside Cameroon's bounding box. The box also takes in thin strips of
neighbouring countries, which are removed later with a boundary file.

Usage: python src/fetch_ookla.py 2022 2026
"""
import pathlib
import sys

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "ookla"
BASE = "https://ookla-open-data.s3.amazonaws.com/parquet/performance/type=mobile"
BBOX = dict(lon_min=8.4, lon_max=16.2, lat_min=1.6, lat_max=13.1)


def main(first_year, last_year):
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    for year in range(first_year, last_year + 1):
        for q in range(1, 5):
            out = OUT / f"cmr_mobile_{year}q{q}.parquet"
            if out.exists():
                continue
            url = f"{BASE}/year={year}/quarter={q}/{year}-{(q - 1) * 3 + 1:02d}-01_performance_mobile_tiles.parquet"
            try:
                con.execute(f"""
                    COPY (
                        SELECT quadkey, tile_x AS lon, tile_y AS lat, avg_d_kbps, avg_u_kbps,
                               avg_lat_ms, tests, devices, {year} AS year, {q} AS quarter
                        FROM read_parquet('{url}')
                        WHERE tile_x BETWEEN {BBOX['lon_min']} AND {BBOX['lon_max']}
                          AND tile_y BETWEEN {BBOX['lat_min']} AND {BBOX['lat_max']}
                    ) TO '{out.as_posix()}' (FORMAT parquet)
                """)
                n = con.execute(f"SELECT count(*) FROM '{out.as_posix()}'").fetchone()[0]
                print(f"{year} Q{q}: {n} tiles")
            except duckdb.Error as e:
                # Older files lack tile_x/tile_y, and the latest quarter may not exist yet.
                print(f"{year} Q{q}: skipped ({str(e).splitlines()[0][:90]})")


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
