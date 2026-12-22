"""Turn one tariff snapshot into a clean table: one row per data bundle.

Usage: python src/build_tariffs.py 2026-11-06
Output: data/clean/tariffs_<date>.csv
"""
import csv
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

# Orange page -> (family, validity in days, volume is per day?)
ORANGE_PAGES = {
    "orange_24h": ("Internet 24h", 1, False),
    "orange_3j": ("Internet 3 jours", 3, False),
    "orange_mois": ("Internet mois", 30, False),
    "orange_giga_3j": ("Giga Data 3j", 3, True),
    "orange_giga_7j": ("Giga Data 7j", 7, True),
    "orange_giga_15j": ("Giga Data 15j", 15, True),
    "orange_giga_30j": ("Giga Data 30j", 30, True),
    "orange_giga_night": ("Giga Night", 1, False),
}

MTN_VALIDITY = {"24H": 1, "3D": 3, "7D": 7, "30D": 30, "00H-06H": 1}


def to_mb(value, unit):
    value = float(value.replace(",", "."))
    return value * 1024 if unit.lower().startswith("g") else value


def row(operator, family, name, price, mb_per_unit, days, per_day, note=""):
    total_mb = mb_per_unit * days if per_day else mb_per_unit
    return {
        "operator": operator,
        "family": family,
        "bundle": name,
        "price_fcfa": price,
        "validity_days": days,
        "volume_is_daily": per_day,
        "total_mb": round(total_mb),
        "fcfa_per_gb": round(price / (total_mb / 1024)),
        "note": note,
    }


def parse_mtn(text):
    rows = []
    # Classic bundles, e.g. "500F = 600Mb/24H" or "10000F = 30Gb (1Gb/D)".
    for line in text.splitlines():
        m = re.match(r"(\d+)F = ([\d.]+)\s*(Mb|Gb|Gob)\s*/?\s*(24H|\d+D|00H-06H)?", line.strip())
        if not m:
            continue
        price, vol, unit, val = m.groups()
        if "(1Gb/D)" in line:
            val = "30D"
        note = "night only, 00h-06h" if val == "00H-06H" else ""
        rows.append(row("MTN", "Classic", line.strip(), int(price), to_mb(vol, unit), MTN_VALIDITY[val], False, note))

    # Giga Surf blocks: name, list of prices, "N Days", list of daily volumes.
    lines = [l.strip() for l in text.splitlines()]
    for i, l in enumerate(lines):
        m = re.match(r"Giga Surf (\d+)D$", l)
        if not m:
            continue
        days = int(m.group(1))
        prices, vols, j = [], [], i + 1
        while re.fullmatch(r"[\d,]+", lines[j]):
            prices.append(int(lines[j].replace(",", "")))
            j += 1
        j += 1  # the "N Days" line
        while re.fullmatch(r"[\d.]+(Mb|Gb)/D", lines[j]):
            vols.append(lines[j])
            j += 1
        # The 3-day block lists 5 prices for 5 volumes; others list 7 and 7.
        for p, v in zip(prices, vols):
            vm = re.match(r"([\d.]+)(Mb|Gb)/D", v)
            rows.append(row("MTN", f"Giga Surf {days}D", f"{v} for {days} days", p, to_mb(*vm.groups()), days, True))
    return rows


def parse_orange(rendered):
    rows = []
    for line in rendered.splitlines():
        if line.startswith("#") or "|" not in line:
            continue
        page, cards = [s.strip() for s in line.split("|", 1)]
        if page not in ORANGE_PAGES:
            continue
        family, days, per_day = ORANGE_PAGES[page]
        for m in re.finditer(r"([\d,]+) (Mo|Go)( Nuit| Quotidien)? ([\d ]+?) FCFA", cards):
            vol, unit, kind, price = m.groups()
            price = int(price.replace(" ", ""))
            daily = per_day or (kind or "").strip() == "Quotidien"
            note = ""
            if (kind or "").strip() == "Nuit":
                note = "night only"
            if page == "orange_giga_night":
                note = "night only, 23h59-06h, My Orange app only"
            if page == "orange_giga_30j" and vol == "5" and price == 32250:
                note = "price looks wrong: same as 15-day 5 Go and cheaper than 4 Go/30 days"
            name = f"{vol} {unit}{kind or ''}" + (f" per day for {days} days" if daily else "")
            rows.append(row("Orange", family, name, price, to_mb(vol, unit), days, daily, note))
    return rows


def main(date):
    snap = ROOT / "data" / "raw" / "tariffs" / date
    rows = parse_mtn((snap / "mtn_internet.txt").read_text(encoding="utf-8"))
    rows += parse_orange((snap / "orange_rendered.txt").read_text(encoding="utf-8"))
    for r in rows:
        r["captured"] = date
    out = ROOT / "data" / "clean" / f"tariffs_{date}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} bundles -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
