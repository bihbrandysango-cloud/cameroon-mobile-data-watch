"""Download archived copies of MTN and Orange data-bundle pages from the
Internet Archive (Wayback Machine), so prices can be compared over time.

One copy per page per month at most. Raw HTML goes to
data/raw/wayback/<page>/<timestamp>.html, with an index.csv listing them all.

Usage: python src/fetch_wayback.py
"""
import csv
import json
import pathlib
import time

import requests

HEADERS = {"User-Agent": "cameroon-mobile-data-watch/0.1 (personal research project)"}
CDX = "http://web.archive.org/cdx/search/cdx"

# Data-bundle pages found in the archive index (see notes/data_sources.md).
PAGES = {
    "mtn_data_bundles_2019": "mtn.cm/service-solution/data-bundles/",
    "mtn_classic_2019": "mtn.cm/personal/internet/data-bundles/classic/",
    "mtn_giga_surf_2019": "mtn.cm/personal/internet/data-bundles/giga-surf/",
    "mtn_wanda_net_2019": "mtn.cm/personal/internet/data-bundles/wanda-net/",
    "mtn_find_bundle_2018": "www.mtn.cm/fr/internet/enjoy-the-fastest-internet-in-cameroon/find-a-data-bundle/",
    "mtn_mobile_internet_2024": "mtn.cm/offers/mobile-internet/",
    "mtn_mobile_internet_2026": "mtn.cm/offers/mobile-internet-2/",
    "orange_internet_giga": "www.orange.cm/fr/catalogs/internet-giga.html",
    "orange_internet_classique": "www.orange.cm/fr/catalogs/forfait-internet-classique.html",
    "orange_giga_3j": "www.orange.cm/fr/internet-giga/offres-et-services-internet/forfaits-giga-data-3-jours.html",
    "orange_giga_7j": "www.orange.cm/fr/internet-giga/offres-et-services-internet/forfaits-giga-data-7-jours.html",
    "orange_giga_15j": "www.orange.cm/fr/internet-giga/offres-et-services-internet/forfaits-giga-data-15-jours.html",
    "orange_giga_30j": "www.orange.cm/fr/internet-giga/offres-et-services-internet/forfaits-giga-data-30-jours.html",
    "orange_giga_night": "www.orange.cm/fr/internet-giga/offres-et-services-internet/giga-night.html",
    "orange_24h": "www.orange.cm/fr/forfait-internet-classique/offres-et-services-internet/forfaits-internet-mobile-24h.html",
    "orange_3j": "www.orange.cm/fr/forfait-internet-classique/offres-et-services-internet/forfaits-internet-mobile-3-jours.html",
    "orange_mois": "www.orange.cm/fr/forfait-internet-classique/offres-et-services-internet/forfaits-internet-mobile-mois.html",
    "orange_forfaits_2015": "www.orange.cm/fr/internet/forfaits-internet-mobile/",
    "orange_offres_internet_2016": "www.orange.cm/2/particuliers/1/27/les-offres-internet-534.html",
    "orange_bon_plan_data_2016": "www.orange.cm/2/particuliers/1/27/bon-plan-data-593.html",
}

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "wayback"


def snapshots(url):
    params = {"url": url, "output": "json", "fl": "timestamp,original",
              "filter": "statuscode:200", "collapse": "timestamp:6"}
    content = get_archived(requests.Request("GET", CDX, params=params).prepare().url)
    rows = json.loads(content) if content and content.strip() else []
    return rows[1:] if rows else []


def get_archived(url, tries=4):
    """The archive refuses connections when hit too often, so back off and retry."""
    for attempt in range(tries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=120)
            if r.ok:
                return r.content
            print(f"  status {r.status_code}")
        except (requests.ConnectionError, requests.Timeout):
            print("  refused or timed out, waiting")
        time.sleep(60 * (attempt + 1))
    return None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    index = []
    for name, url in PAGES.items():
        snaps = snapshots(url)
        print(f"{name}: {len(snaps)} snapshots")
        (OUT / name).mkdir(exist_ok=True)
        for ts, original in snaps:
            path = OUT / name / f"{ts}.html"
            if not path.exists():
                # "id_" asks for the page as archived, without the Wayback toolbar.
                content = get_archived(f"https://web.archive.org/web/{ts}id_/{original}")
                if content is None:
                    print(f"  {ts} gave up")
                    continue
                path.write_bytes(content)
                time.sleep(5)
            index.append([name, ts, original, path.relative_to(ROOT).as_posix()])
        time.sleep(1)
    with open(OUT / "index.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["page", "timestamp", "url", "file"])
        w.writerows(index)
    print(f"{len(index)} archived pages listed in {OUT / 'index.csv'}")


if __name__ == "__main__":
    main()
