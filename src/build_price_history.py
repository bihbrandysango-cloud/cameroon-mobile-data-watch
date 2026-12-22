"""Turn the 177 archived MTN and Orange bundle pages into one price-history table.

Why: comparing whole web pages would flag every redesign as a "change". Instead we
pull out only the facts that matter for each bundle (price, data amount, validity)
and line the same bundle up across dates.

Each page layout is different, so each layout gets its own pattern (see PATTERNS).
Orange pages from 2020 on load their prices with JavaScript, so the saved copies
hold the bundle sizes but not the prices: those rows have a blank price.

Usage:  python src/build_price_history.py
Output: data/clean/price_history.csv   one row per bundle per saved copy
        data/clean/price_changes.csv   what changed for each bundle, and when
"""
import csv
import pathlib
import re

from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parents[1]
INDEX = ROOT / "data" / "raw" / "wayback" / "index.csv"
OUT_HISTORY = ROOT / "data" / "clean" / "price_history.csv"
OUT_CHANGES = ROOT / "data" / "clean" / "price_changes.csv"

# Validity in days for Orange 2020+ pages where the page name tells us the period.
ORANGE_DAILY_PAGES = {"orange_giga_3j": 3, "orange_giga_7j": 7, "orange_giga_15j": 15, "orange_giga_30j": 30}

VOL = r"[\d.,]+ ?(?:MB|GB|Mb|Gb|Mo|Go)"  # a data amount, e.g. "600MB", "1,2 Go"
PRICE = r"\d[\d  .,]*"                      # a price, e.g. "1 200", "2.550", "1,000"

# One pattern per page layout. The page text is joined with " | " between pieces,
# so "|" marks the border between two separate bits of text on the page.
PATTERNS = [
    # MTN cards 2019-2023: "Mobile Surf day 500 | 600MB | Internet Volume | 500 XAF | Valid | 24 hours"
    ("mtn_card", re.compile(rf"(Mobile Surf [^|]*?) \| ({VOL}) \| Internet Volume \| ({PRICE}) ?XAF \| Valid \| ([^|]+)")),
    # MTN Giga Surf 2019-2023: "Mobile Surf 3days 1200 | 1 200XAF | 3GB Internet Volume | 1GB/day for 3days"
    ("mtn_giga", re.compile(rf"(Mobile Surf \d+ ?days [\d ]+) \| ({PRICE}) ?XAF \| ({VOL}) Internet Volume \| ({VOL})/day for (\d+) ?days")),
    # MTN French page 2018-2019: "Mobile Surf 3Days 1200 | 3 Go | Valable 3 jours | 1.200 XAF"
    ("mtn_fr", re.compile(rf"(Mobile Surf [^|]*?) \| ({VOL}) \| Valable (\d+) [jJ]ours? \| ({PRICE}) XAF")),
    # MTN promo banner 2022-2023: "3GB | = | 1,000F | valid 1 day"
    ("mtn_promo", re.compile(rf"({VOL}) \| = \| ({PRICE})F \| valid (\d+) days?")),
    # Orange price table 2015: "Jour + | 24h | 500 | 300 Mo"
    ("orange_2015", re.compile(rf"([^|]{{2,40}}?) \| (24h|\d+ ?j(?:ours)?) \| ({PRICE}) \| ({VOL})")),
    # Orange 2020+ classic: "Volume Data : | 600 Mo | Validité : | 24 heures"  (no price in the saved HTML)
    ("orange_card", re.compile(rf"Volume (?:Data|internet) : \| ({VOL}) \| Validit. : \| ([^|]+)")),
    # Orange 2020+ Giga Data: "Volume quotidien | : 2Go/J"  (daily amount; no price in the saved HTML)
    ("orange_giga", re.compile(rf"Volume(?: \| |.)?quotidien \| : ({VOL})/J")),
]


def to_mb(text):
    """'1,2 Go' -> 1228.8 ; '600MB' -> 600.0"""
    m = re.match(r"([\d.,]+) ?([MG])", text, re.I)
    num = m.group(1)
    # "1.200" in French means 1200, but "1.2" means 1.2: only treat "." as a
    # thousands mark when exactly three digits follow it.
    num = re.sub(r"[.,](?=\d{3}\b)", "", num).replace(",", ".")
    value = float(num)
    return value * 1024 if m.group(2).upper() == "G" else value


def to_fcfa(text):
    """'1 200' / '2.550' / '1,000' -> 1200 / 2550 / 1000"""
    digits = re.sub(r"[^\d]", "", text)
    return int(digits) if digits else None


def to_days(text):
    """'24 hours' -> 1, '7 days' -> 7, '30 jours uniquement la nuit' -> 30, '2 hours' -> 1"""
    t = text.lower()
    if "night" in t or "nuit" in t or "00h" in t:  # night bundles: one night
        return 1
    if "hour" in t or "heure" in t or t.strip() in ("24h",) or "6h00" in t:
        return 1
    m = re.search(r"(\d+)", t)
    return int(m.group(1)) if m else None


def is_night(name, page):
    """Night-only bundles cost far less, so they must not be lined up with day bundles."""
    return "night" in name.lower() or "nuit" in name.lower() or page == "orange_giga_night"


def page_text(path):
    """Visible text of a saved page, pieces joined by ' | '. Scripts and styles removed."""
    html = pathlib.Path(path).read_text(encoding="utf-8", errors="ignore")
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    pieces = [p.strip() for p in soup.get_text("\n").splitlines() if p.strip()]
    return " | ".join(pieces)


def extract(page, text):
    """Return a list of bundles found in one page's text."""
    found = []
    for layout, pattern in PATTERNS:
        for m in pattern.finditer(text):
            g = m.groups()
            if layout == "mtn_card":
                found.append(dict(name=g[0].strip(), mb=to_mb(g[1]), price=to_fcfa(g[2]), days=to_days(g[3]), daily=False))
            elif layout == "mtn_giga":
                found.append(dict(name=g[0].strip(), mb=to_mb(g[2]), price=to_fcfa(g[1]), days=int(g[4]), daily=False))
            elif layout == "mtn_fr":
                found.append(dict(name=g[0].strip(), mb=to_mb(g[1]), price=to_fcfa(g[3]), days=int(g[2]), daily=False))
            elif layout == "mtn_promo":
                found.append(dict(name=f"Promo {g[0]}", mb=to_mb(g[0]), price=to_fcfa(g[1]), days=int(g[2]), daily=False))
            elif layout == "orange_2015":
                found.append(dict(name=g[0].strip(), mb=to_mb(g[3]), price=to_fcfa(g[2]), days=to_days(g[1]), daily=False))
            elif layout == "orange_card":
                found.append(dict(name=g[0].strip(), mb=to_mb(g[0]), price=None, days=to_days(g[1]), daily=False))
            elif layout == "orange_giga" and page in ORANGE_DAILY_PAGES:
                days = ORANGE_DAILY_PAGES[page]
                found.append(dict(name=f"{g[0]} per day", mb=to_mb(g[0]) * days, price=None, days=days, daily=True))
            if found and "layout" not in found[-1]:
                found[-1]["layout"] = layout
    # The same bundle often appears twice (mobile and desktop menus): keep one.
    unique = {}
    for b in found:
        unique.setdefault((round(b["mb"]), b["days"], b["price"]), b)
    return list(unique.values())


def main():
    rows = []
    with open(INDEX, encoding="utf-8") as f:
        index = list(csv.DictReader(f))
    for snap in index:
        operator = "MTN" if snap["page"].startswith("mtn") else "Orange"
        date = f"{snap['timestamp'][:4]}-{snap['timestamp'][4:6]}-{snap['timestamp'][6:8]}"
        for b in extract(snap["page"], page_text(ROOT / snap["file"])):
            fcfa_per_gb = round(b["price"] / (b["mb"] / 1024)) if b["price"] and b["mb"] else None
            rows.append({
                "date": date, "operator": operator, "page": snap["page"], "layout": b["layout"],
                "bundle": b["name"], "total_mb": round(b["mb"]), "validity_days": b["days"],
                "volume_is_daily": b["daily"], "night_only": is_night(b["name"], snap["page"]), "price_fcfa": b["price"], "fcfa_per_gb": fcfa_per_gb,
            })
    rows.sort(key=lambda r: (r["operator"], r["total_mb"], r["validity_days"] or 0, r["date"]))

    OUT_HISTORY.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_HISTORY, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    # Today's prices (6 Nov 2026 snapshot), to compare the old pages with now.
    today = {}
    today_file = ROOT / "data" / "clean" / "tariffs_2026-11-06.csv"
    with open(today_file, encoding="utf-8") as f:
        for t in csv.DictReader(f):
            key = (t["operator"], round(float(t["total_mb"])), int(t["validity_days"]), "night" in (t["note"] + t["bundle"]).lower())
            today.setdefault(key, set()).add(int(t["price_fcfa"]))

    # Line up each bundle (operator + data amount + validity) across dates.
    # We match on amount + validity, not on the name, because operators rename
    # bundles ("Jour" became "forfait 3G Jour"). names_seen shows when a match
    # joined two differently named offers, so a person can check it.
    changes = []
    groups = {}
    for r in rows:
        groups.setdefault((r["operator"], r["total_mb"], r["validity_days"], r["night_only"]), []).append(r)
    for (op, mb, days, night), rs in groups.items():
        priced = [r for r in rs if r["price_fcfa"]]
        prices = sorted({r["price_fcfa"] for r in priced})
        history = []
        for r in sorted(priced, key=lambda r: r["date"]):
            if not history or history[-1][1] != r["price_fcfa"]:
                history.append((r["date"], r["price_fcfa"]))
        changes.append({
            "operator": op, "total_mb": mb, "validity_days": days, "night_only": night,
            "first_seen": min(r["date"] for r in rs), "last_seen": max(r["date"] for r in rs),
            "copies": len(rs), "copies_with_price": len(priced),
            "prices_seen": " / ".join(str(p) for p in prices),
            "price_changed": len(history) > 1,
            "price_timeline": " -> ".join(f"{d}: {p}F" for d, p in history),
            "names_seen": " / ".join(sorted({r["bundle"] for r in rs})),
            "price_2026_11": " / ".join(str(p) for p in sorted(today.get((op, mb, days, night), []))),
        })
    changes.sort(key=lambda c: (c["operator"], c["validity_days"] or 0, c["total_mb"]))
    with open(OUT_CHANGES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(changes[0]))
        w.writeheader()
        w.writerows(changes)

    pages_with_rows = {r["page"] for r in rows}
    empty = sorted({s["page"] for s in index} - pages_with_rows)
    print(f"{len(rows)} bundle rows from {len(index)} copies -> {OUT_HISTORY.name}")
    print(f"{len(changes)} distinct bundles, {sum(c['price_changed'] for c in changes)} with a price change -> {OUT_CHANGES.name}")
    print("Pages with no bundles found:", ", ".join(empty) or "none")


if __name__ == "__main__":
    main()
