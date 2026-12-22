# Data sources

Collected 6 November 2026. Every file under `data/raw` comes from one of the sources below, and the script that fetched it is named.

## 1. Operator tariffs (prices today)

- **What:** every MTN and Orange mobile data bundle: price, volume, validity.
- **Where:** mtn.cm and orange.cm bundle pages (15 pages). Script: `src/fetch_tariffs.py` saves the raw pages to `data/raw/tariffs/<date>/`. `src/build_tariffs.py` turns them into `data/clean/tariffs_<date>.csv` (78 bundles).
- **Catch:** Orange loads its prices with JavaScript, so they are missing from the saved HTML. They were read from the rendered pages in a browser and saved word for word in `orange_rendered.txt`. Re-check them by hand on each new snapshot.
- **Oddities on the operators' own pages (6 Nov 2026):**
  - Orange Giga Data 30 days, 5 Go/day, is listed at 32,250 FCFA. That is the same as the 15-day price and less than the 4 Go/day bundle (50,400). It's probably a website error, so it's flagged in the `note` column.
  - Orange calls its 9.2 Go monthly bundle "Quotidien" in the description, but the price (8,000 FCFA, the same as MTN's 9.2 GB/30 days) only makes sense for 9.2 GB in total. It's treated as a total.

## 2. Operator tariffs (history)

- **What:** archived copies of the same kinds of pages, back to 2015 for Orange and 2018 for MTN.
- **Where:** Internet Archive Wayback Machine. Script: `src/fetch_wayback.py` → `data/raw/wayback/<page>/<timestamp>.html` + `index.csv`.
- **Catch:** the archive refuses connections when hit too fast, so the script waits and retries. Pages from after about 2022 that load prices by JavaScript may hold names and volumes but no prices.

- **Status 6 Nov:** 120+ archived pages saved. Orange 24h/3j/mois and the 2015-2016 Orange pages were still downloading (the archive was throttling). Re-run the script to finish, since it skips files it already has.
- **First look:** archived MTN Giga Surf pages (Nov 2019 to Jan 2023) list prices in XAF, and they are **the same as today's**, bundle for bundle. The sticker price hasn't moved since 2019. The 2019-2023 MTN pages also show an out-of-bundle rate of 0.005 F/KB (about 5,200 F per GB), which only applies "if the customer has chosen to browse out of bundle". Orange says on its site that main credit is *not* charged when a bundle runs out. Both points are worth testing.
- Orange archived pages load prices by JavaScript too, so they hold bundle names and volumes but no prices.

## 3. International price benchmarks

- **ITU ICT Price Baskets 2008-2025** (`ITU_ICTPriceBaskets_2008-2025.xlsx`, ITU website). This is the official UN series, with prices in USD, PPP and **% of monthly income (GNI per capita)**. Cameroon has data-only baskets from 2018. Extracted for Cameroon and 11 peer countries to `data/clean/itu_mobile_data_baskets.csv` by `src/build_benchmarks.py`.
- **Cable.co.uk worldwide mobile data pricing** (`cable_worldwide_mobile_data_pricing.xlsx`). Average USD price of 1 GB, 2019-2023 → `data/clean/cable_price_per_gb.csv`.
  - **Correction:** websites quoting Cameroon at "$1.63/GB, 140th of 237" call it 2026 data. The downloadable file shows those figures were sampled on **30 Aug 2023**. Use ITU for anything after 2023.

## 4. Network speed

- **What:** Speedtest by Ookla open data, mobile tiles (about 600 m squares), with average download and upload speed, latency, number of tests and devices, by quarter, 2022 Q1 to 2026 Q3.
- **Where:** public bucket `ookla-open-data`. Script: `src/fetch_ookla.py` → `data/raw/ookla/cmr_mobile_<year>q<q>.parquet`.
- **Catch:** **all networks are combined**, so this shows speed in Cameroon, not MTN vs Orange. The bounding box includes strips of Nigeria, Chad, CAR, Gabon, Congo and Equatorial Guinea; `src/speed_by_region.py` removes them with the geoBoundaries Cameroon outline. Licence CC BY-NC-SA 4.0: credit Ookla, non-commercial use only.

## 5. Customer complaints

- **What:** Google Play reviews of MyMTN Cameroon (`com.mtn.mtncmr3`) and Orange Max it Cameroon (`com.orange.myorange.ocm`), in French and English.
- **Where:** Script: `src/fetch_reviews.py` → `data/raw/reviews/play_reviews.csv`. Reviewer names are not stored.
- **Catch:** reviews come from app users only, and people write mostly when they are unhappy. They show what people complain about and when, not how common a problem is.

## 6. Not collected yet

- **ART quality audits and sanctions** (art.cm): PDFs and press releases, to be read by hand.
- **Google Trends** ("forfait internet", "MTN data", "Orange data"): can be added later. The unofficial API often blocks scripts.
- **Opensignal / GSMA reports:** summary figures only. No raw data is public.
- **Usage data per subscriber:** only MTN and Orange have it. Not available publicly.

## News context

- ITWeb Africa, 2 Nov 2026, "Cameroon users protest poor mobile services". Boycott on Friday 30 Oct 2026.
- Techpoint Africa, 3 Nov 2026, "Why Cameroon subscribers are turning against MTN and Orange". Covers ART's July 2025 fines (CFA 2.6 bn) and its 2026 reviews of MTN (July) and Orange (22-23 Oct).
