"""Save today's MTN and Orange Cameroon data-bundle pages.

Each run writes a dated snapshot: the raw HTML, every HTML table as rows,
and the page text. Prices are parsed later, so the raw copy is always kept.

Usage: python src/fetch_tariffs.py
"""
import csv
import datetime as dt
import pathlib
import re
import time

import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "cameroon-mobile-data-watch/0.1 (personal research project)"}

PAGES = {
    "mtn_internet": "https://mtn.cm/offers/welcome-to-the-mtn-internet-space/",
    "mtn_social": "https://mtn.cm/offers/whatsapp-tiktok-bundles",
    "mtn_wanda": "https://mtn.cm/offers/mtn-wanda-mtn-plus/",
    "orange_24h": "https://www.orange.cm/fr/mobile/offres/data/forfaits-internet-mobile-24h.html",
    "orange_3j": "https://www.orange.cm/fr/mobile/offres/data/forfaits-internet-mobile-3-jours.html",
    "orange_mois": "https://www.orange.cm/fr/mobile/offres/data/forfaits-internet-mobile-mois.html",
    "orange_giga_3j": "https://www.orange.cm/fr/mobile/offres/data/forfaits-giga-data-3-jours.html",
    "orange_giga_7j": "https://www.orange.cm/fr/mobile/offres/data/forfaits-giga-data-7-jours.html",
    "orange_giga_15j": "https://www.orange.cm/fr/mobile/offres/data/forfaits-giga-data-15-jours.html",
    "orange_giga_30j": "https://www.orange.cm/fr/mobile/offres/data/forfaits-giga-data-30-jours.html",
    "orange_giga_night": "https://www.orange.cm/fr/mobile/offres/data/giga-night.html",
    "orange_my_way": "https://www.orange.cm/fr/mobile/offres/data/my-way-data.html",
    # Orange's own explanations of how data is counted and used up.
    "orange_faq_giga_mega": "https://www.orange.cm/fr/que-signifie-giga-data-et-mega-data.html",
    "orange_faq_gerer_data": "https://www.orange.cm/fr/gerer-sa-data.html",
    "orange_faq_forfait_epuise": "https://www.orange.cm/fr/que-se-passe-quand-mon-forfait-sepuise.html",
}

ROOT = pathlib.Path(__file__).resolve().parents[1]


def save_snapshot(name, html, out_dir, source_url, captured):
    """Write raw HTML, page text and table rows for one page."""
    (out_dir / f"{name}.html").write_text(html, encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    main = soup.find("main") or soup
    text = re.sub(r"\n{2,}", "\n", main.get_text("\n", strip=True))
    (out_dir / f"{name}.txt").write_text(text, encoding="utf-8")

    rows = []
    for t_idx, table in enumerate(main.find_all("table")):
        for r_idx, tr in enumerate(table.find_all("tr")):
            cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
            rows.append([name, source_url, captured, t_idx, r_idx, *cells])
    return rows


def main():
    today = dt.date.today().isoformat()
    out_dir = ROOT / "data" / "raw" / "tariffs" / today
    out_dir.mkdir(parents=True, exist_ok=True)

    all_rows = []
    for name, url in PAGES.items():
        r = requests.get(url, headers=HEADERS, timeout=30)
        print(f"{r.status_code}  {name}")
        if r.ok:
            all_rows += save_snapshot(name, r.text, out_dir, url, today)
        time.sleep(2)

    with open(out_dir / "tables.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["page", "url", "captured", "table", "row", "cells..."])
        w.writerows(all_rows)
    print(f"{len(all_rows)} table rows -> {out_dir / 'tables.csv'}")


if __name__ == "__main__":
    main()
