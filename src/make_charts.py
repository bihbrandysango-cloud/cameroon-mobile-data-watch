"""Draw the four README charts from the clean tables.

Run after the analysis scripts:  python src/make_charts.py
Output: docs/charts/*.png
"""
import pathlib

import matplotlib

matplotlib.use("Agg")  # draw to files, no window
import matplotlib.pyplot as plt
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "docs" / "charts"
OUT.mkdir(parents=True, exist_ok=True)

# One colour per operator, kept the same in every chart; grey for context.
COLOURS = {"MTN": "#c98a1a", "Orange": "#692161"}
HIGHLIGHT, GREY, INK = "#d6338a", "#b8b0b5", "#2b2128"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
    "axes.spines.right": False, "axes.edgecolor": GREY, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.titleweight": "bold",
    "axes.titlesize": 12, "axes.titlelocation": "left",
})


def save(fig, name, source):
    fig.text(0.01, 0.01, f"Source: {source}. Chart: Cameroon Mobile Data Watch.", fontsize=8, color="#6b6168")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / name, dpi=160)
    plt.close(fig)
    print("saved", OUT / name)


def price_per_gb():
    d = pd.read_csv(CLEAN / "price_per_gb_by_bundle.csv")
    d = d[(d.type == "one-off volume") & ~d.night_only & ~d.suspect_price]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for op, g in d.groupby("operator"):
        ax.scatter(g.total_mb / 1024, g.fcfa_per_gb, s=38, color=COLOURS[op], label=op, alpha=0.85)
    ax.set_xscale("log")
    ax.set_xticks([0.1, 0.25, 0.5, 1, 2, 5, 10, 25, 50])
    ax.set_xticklabels(["0.1", "0.25", "0.5", "1", "2", "5", "10", "25", "50"])
    ax.set_xlabel("Bundle size (GB, log scale)")
    ax.set_ylabel("Price per GB (F CFA)")
    ax.set_title("Small bundles cost up to 7 times more per GB")
    top = d.loc[d.fcfa_per_gb.idxmax()]
    ax.annotate(f"{top.bundle}\n{top.fcfa_per_gb:,.0f} F per GB", (top.total_mb / 1024, top.fcfa_per_gb),
                xytext=(40, -40), textcoords="offset points", fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=GREY, lw=0.8))
    ax.legend(frameon=False)
    ax.grid(axis="y", color="#eee")
    save(fig, "1_price_per_gb.png", "MTN and Orange websites, 6 Nov 2026 (one-off daytime bundles)")


def affordability():
    d = pd.read_csv(CLEAN / "affordability_peers.csv").dropna(subset=["1 GB 2025 % income"])
    d = d.sort_values("1 GB 2025 % income")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    colours = [HIGHLIGHT if c == "CMR" else GREY for c in d.iso3]
    ax.barh(d.country, d["1 GB 2025 % income"], color=colours)
    ax.axvline(2, color=INK, lw=1, ls="--", zorder=0)
    ax.text(2.05, -0.6, "UN target: under 2%", fontsize=8.5, color=INK, va="bottom")
    for y, v in enumerate(d["1 GB 2025 % income"]):
        ax.text(v + 0.08, y, f"{v:.2f}%", va="center", fontsize=8.5,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))
    ax.set_xlabel("Cheapest 1 GB plan as % of average monthly income, 2025")
    ax.set_title("Cameroon misses the UN affordability target")
    save(fig, "2_affordability.png", "ITU ICT Price Baskets 2025")


def speed_by_region():
    d = pd.read_csv(CLEAN / "speed_by_region_quarter.csv")
    latest = d.period.max()
    d = d[d.period == latest].sort_values("median_download_mbps")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.barh(d.region, d.median_download_mbps, color=[HIGHLIGHT if v == d.median_download_mbps.min() else GREY for v in d.median_download_mbps])
    for y, (v, n) in enumerate(zip(d.median_download_mbps, d.tests)):
        ax.text(v + 0.4, y, f"{v:.1f}  ({n:,.0f} tests)", va="center", fontsize=8.5)
    ax.set_xlim(0, d.median_download_mbps.max() * 1.3)
    ax.set_xlabel(f"Median mobile download speed, Mbps ({latest})")
    ax.set_title("Same prices everywhere, very different speeds")
    save(fig, "3_speed_by_region.png", "Speedtest by Ookla open data, all networks combined")


def review_topics():
    src = CLEAN / "reviews_tagged.csv"  # built by review_topics.py from raw reviews; not in the repo
    if not src.exists():
        print("skipped chart 4: run fetch_reviews.py and review_topics.py first")
        return
    t = pd.read_csv(src, parse_dates=["at"])
    bad = t[(t.score <= 2) & (t["at"] >= "2022-01-01")]
    topics = {"app_bugs": "App bugs", "network": "Network", "customer_service": "Customer service",
              "price": "Price", "charged_not_served": "Charged, not served", "scam_accusation": "Scam accusation",
              "drain": "Data drains fast"}
    share = bad.groupby("operator")[list(topics)].mean().T * 100
    share = share.loc[share.mean(axis=1).sort_values().index]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    y = range(len(share))
    ax.barh([i + 0.2 for i in y], share["MTN"], height=0.4, color=COLOURS["MTN"], label="MyMTN")
    ax.barh([i - 0.2 for i in y], share["Orange"], height=0.4, color=COLOURS["Orange"], label="Orange Max it")
    ax.set_yticks(list(y))
    ax.set_yticklabels([topics[k] for k in share.index])
    ax.set_xlabel("% of 1-2 star reviews mentioning the topic (2022 to Nov 2026)")
    ax.set_title("Bad reviews are about broken apps, not data drain")
    ax.legend(frameon=False, loc="lower right")
    save(fig, "4_review_topics.png", "Google Play reviews, keyword tagging checked by hand")


if __name__ == "__main__":
    price_per_gb()
    affordability()
    speed_by_region()
    review_topics()
