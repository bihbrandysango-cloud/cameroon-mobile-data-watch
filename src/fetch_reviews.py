"""Collect Google Play reviews of the MTN and Orange Cameroon customer apps.

These are the apps people use to buy bundles and check balances, so complaints
about data running out show up in their reviews. Reviewer names and photos are
not kept: only the review text, stars, date, app version and the company reply.

Usage: python src/fetch_reviews.py [max_per_app_and_language]
"""
import pathlib
import sys

import pandas as pd
from google_play_scraper import Sort, reviews

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "reviews"

APPS = {
    "MTN": "com.mtn.mtncmr3",              # MyMTN Cameroon
    "Orange": "com.orange.myorange.ocm",   # Orange Max it (Cameroon)
}
KEEP = ["reviewId", "content", "score", "thumbsUpCount", "reviewCreatedVersion", "at", "replyContent", "repliedAt"]


def fetch(app_id, lang, limit):
    rows, token = [], None
    while len(rows) < limit:
        batch, token = reviews(app_id, lang=lang, country="cm", sort=Sort.NEWEST,
                               count=min(200, limit - len(rows)), continuation_token=token)
        rows += batch
        if not batch or token is None:
            break
    return rows


def main(limit):
    OUT.mkdir(parents=True, exist_ok=True)
    frames = []
    for operator, app_id in APPS.items():
        for lang in ["fr", "en"]:
            got = fetch(app_id, lang, limit)
            d = pd.DataFrame(got)
            if d.empty:
                continue
            d = d[KEEP].assign(operator=operator, app_id=app_id, lang_requested=lang)
            print(f"{operator} {lang}: {len(d)} reviews, {d['at'].min():%Y-%m-%d} to {d['at'].max():%Y-%m-%d}")
            frames.append(d)
    allr = pd.concat(frames).drop_duplicates("reviewId")
    allr.to_csv(OUT / "play_reviews.csv", index=False)
    print(f"{len(allr)} unique reviews -> {OUT / 'play_reviews.csv'}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 20000)
