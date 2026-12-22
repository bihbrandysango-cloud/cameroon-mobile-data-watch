"""Step 5: what do people complain about in the MTN and Orange apps, and did it change
around the 30 October 2026 boycott?

Input:  data/raw/reviews/play_reviews.csv   24,137 Google Play reviews (MyMTN, Orange Max it), FR + EN
Output: data/clean/reviews_tagged.csv       each review with its complaint topics (no reviewer names)
        data/clean/review_topics_monthly.csv   share of reviews per topic, per operator, per month
        printed findings

Method: a keyword list per topic, in French and English, written after reading a
sample of real reviews. A review can have several topics, or none. Keyword
tagging is simple and transparent (anyone can check why a review got a tag), but
it misses sarcasm and spelling it hasn't seen. The script prints a few examples
per topic so a person can check the tags make sense.
"""
import pathlib
import re

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"

# Each topic: list of patterns (lower-case, accents kept). \b = word boundary.
TOPICS = {
    # Data running out too fast, or credit eaten after the bundle ends.
    # (Narrow on purpose: a first version that included "arnaque"/"vol" mostly
    # caught a different complaint, money taken for a bundle never received.)
    "drain": [
        r"fini(t|ssent)? (trop |très )?(vite|rapidement)", r"s'épuise", r"épuis", r"bouff", r"mang(e|ent) (mes |les )?(méga|mo|go|data|crédit)",
        r"crédit principal", r"disparai", r"pompe",
        r"finish(es|ed)? (so |too |very )?(fast|quick)", r"(data|credit|airtime) (disappear|vanish)",
        r"\bdrain", r"eat(s|ing)? (my )?(data|credit|airtime)",
    ],
    # Calling the operator thieves or scammers (strong anger, cause not always given).
    "scam_accusation": [
        r"\bvol(é|er|eur|eurs)?\b", r"racket", r"arnaque", r"escroc", r"\bstole|\bsteal|\btheft|\bthie(f|ves)|\bscam",
    ],
    # The price of bundles or data.
    "price": [
        r"\bcher\b", r"chère", r"coût", r"onéreu", r"prix", r"tarif", r"expensive", r"too costly", r"\bcost(ly)?\b",
    ],
    # Network quality: slow or no internet, coverage.
    "network": [
        r"réseau", r"connexion (lente|faible|médiocre|instable)", r"pas de connexion", r"\b(network|coverage)\b",
        r"internet (lent|slow)", r"slow (internet|connection|network)",
    ],
    # The app itself: crashes, login, updates, errors, balance shown as zero.
    "app_bugs": [
        r"\bbug", r"\bburg", r"plant", r"crash", r"mise à jour", r"\bupdate", r"impossible de (se )?connect", r"(can't|cannot|can not) (log|sign|connect|open)",
        r"erreur", r"\berror", r"ne (fonctionne|marche) (plus|pas)", r"doesn't work|does not work|not working",
        r"lente?\b", r"\bslow\b", r"code (de validation|otp)", r"\botp\b", r"solde (à |a )?(0|zéro)", r"0 ?f\b", r"00u",
    ],
    # Money taken for a service that was not delivered; refunds.
    "charged_not_served": [
        r"débit[ée]", r"prélev", r"rembours", r"refund", r"charged", r"jamais (été )?activ", r"not activated",
        r"coup(e|é|ent|er) (mon |ton |l')?argent", r"\bdeduct", r"(cut|take|took) (the |my )?money",
        r"(pas|jamais) (reçu|eu) (le |mon )?forfait", r"(don't|didn't|did not|never) (give|receive|get)",
    ],
    # Customer service.
    "customer_service": [
        r"service client", r"customer (care|service)", r"\bsav\b", r"réclamation", r"complain",
    ],
}
# "(?:...)" groups without capturing, which also stops a pandas warning.
COMPILED = {t: re.compile("|".join(x.replace("(", "(?:").replace("(?:?:", "(?:") for x in p), re.IGNORECASE)
            for t, p in TOPICS.items()}


def main():
    d = pd.read_csv(ROOT / "data" / "raw" / "reviews" / "play_reviews.csv")
    d["at"] = pd.to_datetime(d["at"])
    d["month"] = d["at"].dt.to_period("M").astype(str)
    text = d["content"].fillna("").str.lower()
    for topic, rx in COMPILED.items():
        d[topic] = text.str.contains(rx)
    topics = list(TOPICS)
    d["any_topic"] = d[topics].any(axis=1)

    keep = ["reviewId", "operator", "at", "month", "score", "content", "thumbsUpCount"] + topics
    d[keep].to_csv(CLEAN / "reviews_tagged.csv", index=False)

    # Compare from Jan 2022: MTN reviews only start in late Oct 2021.
    recent = d[d["at"] >= "2022-01-01"]
    print(f"Reviews from Jan 2022: {len(recent):,} (MTN {sum(recent.operator == 'MTN'):,}, "
          f"Orange {sum(recent.operator == 'Orange'):,})")

    # --- 1. What people complain about (1-2 star reviews) -------------------
    neg = recent[recent.score <= 2]
    print(f"\n1. TOPICS IN 1-2 STAR REVIEWS since Jan 2022 (a review can have several topics)")
    share = neg.groupby("operator")[topics + ["any_topic"]].mean().T.mul(100).round(1)
    share.columns = [f"{c} % of bad reviews" for c in share.columns]
    print(share.to_string())

    # --- 2. Monthly trend ----------------------------------------------------
    g = recent.groupby(["operator", "month"])
    monthly = g.agg(reviews=("score", "size"), avg_stars=("score", "mean"),
                    one_star_share=("score", lambda s: (s == 1).mean()))
    monthly = monthly.join(g[topics].mean())
    monthly = monthly.round(3).reset_index()
    monthly.to_csv(CLEAN / "review_topics_monthly.csv", index=False)

    # --- 3. Around the boycott: Oct 2026 vs the 12 months before -------------
    print("\n2. OCTOBER 2026 (boycott month) vs THE 12 MONTHS BEFORE")
    before = recent[(recent["at"] >= "2025-10-01") & (recent["at"] < "2026-10-01")]
    octo = recent[(recent["at"] >= "2026-10-01") & (recent["at"] < "2026-11-01")]
    for op in ["MTN", "Orange"]:
        b, o = before[before.operator == op], octo[octo.operator == op]
        print(f"   {op}: {len(o)} reviews in Oct 2026 (avg {len(b) / 12:.0f} a month before)")
        print(f"      1-star share: {(b.score == 1).mean():.0%} before -> {(o.score == 1).mean():.0%} in Oct")
        for t in topics:
            print(f"      {t:20} {b[t].mean():5.1%} -> {o[t].mean():5.1%}")

    # --- 4. Examples so a person can check the tags --------------------------
    print("\n3. EXAMPLES PER TOPIC (Oct 2026, to check the tagging)")
    for t in topics:
        ex = octo[octo[t]]["content"].head(2).tolist()
        for e in ex:
            print(f"   [{t}] {e[:150]}")


if __name__ == "__main__":
    main()
