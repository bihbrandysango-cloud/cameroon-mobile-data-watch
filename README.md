# Cameroon Mobile Data Watch

Is mobile data in Cameroon worth what people pay for it? On 30 October 2026, customers boycotted MTN and Orange over bundles they say cost too much and run out too fast. This project tests that complaint with public data up to November 2026: bundle price snapshots from 2018 to 2026 (with gaps, see Limits), the UN affordability benchmark, 19 quarters of speed tests and 24,137 app reviews.

Live demo: [data bill checker](https://bihbrandysango-cloud.github.io/projects/mobile-data-watch/demo.html) · Story page: [bihbrandysango-cloud.github.io/projects/mobile-data-watch](https://bihbrandysango-cloud.github.io/projects/mobile-data-watch/)

Status: analysis done (23 Dec 2026), using public data only: operator websites, the regulator's tariff lists and reports, Ookla, nPerf, ITU and Google Play.

## The short answer

Data in Cameroon is poor value for the people who can least afford it. 1 GB costs 2.29% of average monthly income, above the UN's 2% target, and the smallest bundles cost up to seven times more per GB than larger ones (daytime bundles; night-only bundles excluded). Someone who buys MTN's 500 F daily bundle every day spends 15,000 F a month, about 17% of average monthly income (87,000 F, worked out from ITU's figures). List prices on 33 MTN bundles match the 2018 to 2023 archives, ART's 2023 tariff list and the November 2026 website, while speeds improved, so the problem is not that data got dearer or slower. It is that the bundle system makes light users pay far more per GB than heavy users, and daily allowances expire at midnight whether you used them or not.

## Findings

**1. Spending: data takes a large share of income.** 1 GB costs 2.29% of average monthly income in ITU's 2025 data. Cameroon ranks 7th of 11 African countries (Ghana 0.61%, Nigeria 1.56%). Côte d'Ivoire, Senegal and Chad pay the same 2,000 F CFA for their cheapest 30-day GB; Côte d'Ivoire meets the target because incomes there are higher. Average income hides most people, who earn less, so for a typical person the share is higher still. Daily bundles add up fast: the 500 F daily bundle every day is 15,000 F a month, and MTN's 1 GB-a-day monthly bundle is 10,000 F, about 11% of average monthly income.

![Cheapest 1 GB plan as a share of monthly income, 11 African countries, 2025](docs/charts/2_affordability.png)

**2. Value: small buyers pay up to seven times more per GB** (daytime bundles; night-only bundles excluded). MTN's 200 MB weekly bundle works out at 3,584 F per GB. Its 2 GB daily bundle is 500 F per GB. The people who can only afford small bundles pay the most for each GB.

![Price per GB against bundle size for MTN and Orange one-off bundles](docs/charts/1_price_per_gb.png)

**3. Daily bundles cost more than they look.** "1 GB per day for 30 days" (10,000 F) is advertised at 333 F per GB, but whatever you don't use by midnight is lost. Someone who uses 300 MB a day really pays 1,138 F per GB, 3.4 times the advertised rate. Bigger daily allowances also cost more per GB (Orange: 333 F at 1 GB a day, 420 F at 4 GB a day), the opposite of a bulk discount.

**4. No choice: MTN and Orange charge almost the same.** Of 29 bundles both sell, 15 have the same price and the rest differ by 1.5% on average. On price, customers have nowhere to switch to, which may be why the boycott targeted both.

**5. List prices have not moved since 2018.** I matched 33 MTN bundles across archived copies of mtn.cm (2018 to 2023) and the live site in November 2026. All 33 cost exactly the same, to the franc. The regulator's own tariff lists confirm it: in ART's 2018 and 2023 lists, all 9 MTN bundles I checked have the same price and volume as on the website in November 2026. Orange kept its prices and doubled its standard volumes between 2018 and 2023 (in 2018 the doubled volume was listed as a bonus); nothing has changed since 2023. ITU shows 1 GB rising from 1.52% of income in 2024 to 2.29% in 2025, probably because ITU changed which plan counts as the cheapest 30-day GB (not yet checked against ITU's method notes), not because MTN raised prices.

**6. Speed: improving, but the two sources disagree on how fast.** Ookla's open data gives a median mobile download of 26.2 Mbps in Q3 2026, up from 20.4 in Q1 2022, after a low of 9.5 in Q1 2023. Regions differ a lot: 29.9 Mbps in Littoral, 7.4 in the East, where people pay the same prices for much slower service. nPerf's 2024 report measures far lower average speeds: Orange 12.3 Mbps, MTN 8.7, CAMTEL 2.6, with about half of MTN and Orange tests under 10 Mbps and speeds 40% lower in the evening peak (18:00 to 23:00). The two use different apps, users and statistics (Ookla: median of map tiles; nPerf: average of all tests), so read speed as "better than 2023, uneven, and slow at peak", not as one number.

![Median mobile download speed by region, Q3 2026](docs/charts/3_speed_by_region.png)

**7. Main credit: the old rules were harsh, and MTN's still exist.** When no bundle is active, data is charged to main credit. ART's 2018 list shows Orange charging 6 F for the first 100 KB and 0.6 F per 10 KB after, about 62,900 F per GB, and MTN 0.005 F per KB, about 5,200 F per GB. That is 10 to 125 times the bundle rate, and ART itself notes phones use data in the background without the user acting. By 2023 Orange had stopped charging out of bundle, and MTN's out-of-bundle data was blocked by default but still priced at 5,200 F per GB if switched on. MyMTN reviews in 2026 still describe main credit being eaten when a bundle ends; whether those users had the block switched off is not known.

**8. The state operator is cheaper, and much slower.** CAMTEL's 300 MB-a-day plan for 30 days cost 2,000 F in ART's 2023 list (222 F per GB). MTN's equivalent is 3,750 F (427 F per GB). CAMTEL's average speed in nPerf's 2024 report was 2.6 Mbps, a third of MTN's. The boycott organisers told people to switch to CAMTEL; the data shows what that trade would cost.

**9. App reviews are about broken apps, not drain.** Bugs appear in 19% of MTN's and 26% of Orange's one- and two-star reviews since 2022. "Data finishes too fast" appears in under 1%. In October 2026, MyMTN reviews doubled and 85% were one-star (52% the year before). Most said that after an update the app showed a balance of 0 F, so people couldn't buy bundles. Orange's reviews didn't change that month.

![Share of bad reviews mentioning each complaint topic, MyMTN and Orange Max it](docs/charts/4_review_topics.png)

**10. The regulator agrees service falls short.** ART fined Orange and MTN 2.6 billion F CFA in July 2025, including 200 million against Orange for breaking pricing rules. On 10 November 2026, after an inspection in July and August, it served formal notices over 93 breaches valued at 18.6 billion F CFA, including mobile internet quality in Douala and Bafoussam. ART's complaints dashboard held 997 consumer complaints on 22 September 2026. Sources for these and other press reports are in [notes/online_evidence.md](notes/online_evidence.md).

The drain question is still open. Many people report it, in the press and in a few app reviews, but nobody has published a measured test of what operators deduct against what phones record. This project does not claim drain is proven.

## Method

| Step | Script | Output in `data/clean/` |
|---|---|---|
| Price history from 177 archived pages | `src/build_price_history.py` | `price_history.csv`, `price_changes.csv` |
| Price per GB, daily bundles, MTN vs Orange | `src/price_per_gb.py` | `price_per_gb_by_bundle.csv`, `daily_bundle_real_cost.csv` |
| Affordability vs 10 peer countries | `src/affordability.py` | `affordability_peers.csv`, `affordability_cameroon.csv` |
| Speed by quarter and region | `src/speed_by_region.py` | `speed_by_quarter.csv`, `speed_by_region_quarter.csv` |
| Complaint topics in reviews | `src/review_topics.py` | `review_topics_monthly.csv` |
| Official ART tariffs 2018 and 2023, out-of-bundle rates | `src/official_tariffs.py` | `official_tariffs.csv` |

Some choices worth knowing about:

- Bundles are matched across dates by data amount and validity, not by name, because operators rename them. Night bundles are kept apart from day bundles, and a `names_seen` column shows every name that was joined, so a person can check the match.
- Speed tiles in the bounding box are kept only if their centre falls inside one of Cameroon's 10 regions (a hand-written point-in-polygon test, checked on eight cities on both sides of the border). That removed 57% of tiles, mostly in Nigeria. Speeds are medians weighted by number of tests.
- Review topics come from French and English keyword lists written after reading real reviews. I checked samples by hand: a first "drain" list caught "arnaque" and "vol", which mostly meant money taken for a bundle that never arrived, so that became its own topic.
- Average monthly income (87,000 F) is derived from ITU: 2,000 F is 2.29% of it.

## Limits

- Listed prices only, as of 6 November 2026. Promotions, app-only offers and bonuses are not covered.
- Orange's archived pages from 2020 load prices with JavaScript, so Orange's price history has a gap from 2016 to the November 2026 snapshot. MTN's pages from 2024 have the same problem, so its history jumps from March 2023 to November 2026.
- ITU uses average income (GNI per person), which is higher than what most people earn.
- Ookla's open data combines all networks and comes from tests people choose to run. Some regions had fewer than 40 tests in 2022. Q4 2026, the boycott quarter, was not published yet. A jump in latency from about 30 ms to 100 ms in Q2 2024 looks like a change in how Ookla measures and is not used as a finding.
- Keyword tagging misses sarcasm and unusual spellings. About half the reviews tagged "drain" in my check were real drain complaints, so read that figure as "rare", not as an exact share.
- The usage levels used for daily bundles (300, 500 and 1,024 MB a day) are assumptions, not measurements.
- The ART tariff figures were copied by hand from the two PDFs; each row in `src/official_tariffs.py` names its page. The nPerf figures come from its 2024 report, read from the PDF.
- Press reports in `notes/online_evidence.md` marked "not checked" have not been confirmed against the original document.

## Run it

Commands are for Windows; on macOS or Linux use `.venv/bin/` instead of `.venv/Scripts/`.

```
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt

# collect (slow; saves raw files to data/raw/, which are not in this repo)
.venv/Scripts/python src/fetch_tariffs.py
.venv/Scripts/python src/build_tariffs.py 2026-11-06
.venv/Scripts/python src/fetch_wayback.py
.venv/Scripts/python src/build_benchmarks.py
.venv/Scripts/python src/fetch_ookla.py 2022 2026
.venv/Scripts/python src/fetch_reviews.py

# analyse
.venv/Scripts/python src/build_price_history.py
.venv/Scripts/python src/price_per_gb.py
.venv/Scripts/python src/affordability.py
.venv/Scripts/python src/speed_by_region.py
.venv/Scripts/python -X utf8 src/review_topics.py
.venv/Scripts/python src/official_tariffs.py

# charts (chart 4 needs the raw reviews from fetch_reviews.py)
.venv/Scripts/python src/make_charts.py

# bundle list for the website demo
.venv/Scripts/python src/export_demo_data.py
```

Archived operator pages, raw reviews, the official PDFs and the full ITU and Cable.co.uk tables are left out of the repo: they belong to their owners, and the scripts above download them again. The repo keeps the clean tables, the Ookla extract and the region boundaries. Sources and caveats in detail: [notes/data_sources.md](notes/data_sources.md).

## Credits

Tariff lists and market data: ART (Agence de Régulation des Télécommunications), art.cm. Operator speeds: nPerf, Baromètre des connexions Internet mobiles au Cameroun 2024. Speed data: Speedtest® by Ookla® Global Fixed and Mobile Network Performance Map Tiles (CC BY-NC-SA 4.0). Affordability: ITU ICT Price Baskets 2008-2025. Price benchmarks: Cable.co.uk. Region boundaries: geoBoundaries (CC BY 3.0). Tariff history: Internet Archive Wayback Machine. Reviews: Google Play, reviewer names not stored.

## Licence

Code: MIT (see [LICENSE](LICENSE)). Data stays under its owners' terms above; the Ookla extract is CC BY-NC-SA 4.0, so it can't be used commercially.
