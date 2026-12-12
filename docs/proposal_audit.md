# Proposal-compliance audit

Each research question from the approved proposal (DV-Project-Proposal-BSDS-F-24, OrbitX), checked against the redesigned site. Generated from `backend/viz/story.py`, so it matches the Methods page.

| # | Research question | Status | Where on the site | Note |
|---|---|---|---|---|
| 1 | Global satellite connectivity and cables vs satellite internet | **Fully implemented** | Connectivity · Global (satellites by purpose, internet constellations, cable traffic share, cable map) | Cable traffic share is a cited figure; our cable data gives routes and landings, not traffic volumes. |
| 2 | Satellites passing over Pakistan, position vs coverage | **Fully implemented** | Connectivity · Pakistan (satellites above Pakistan, live map) | Re-validated with SGP4; the page states that overhead does not mean service. |
| 3 | Satellite population vs internet use across countries | **Fully implemented** | Methods · Statistical analysis (correlation) | Weak correlation (r = 0.37) with an income-group check; moved off the dashboard pages because it does not drive the story. |
| 4 | Pakistan's launches, missions, purposes and capabilities | **Fully implemented** | Connectivity · Pakistan (timeline, mission types, live positions, satellites overhead) | Mission types added. Two 2025–26 satellites are not yet in the public catalogue: requires data validation. |
| 5 | Orbital population since 1957: working satellites, rocket bodies, debris | **Fully implemented** | Orbital crowding · Orbit today | Working vs non-working payload split uses two lists two days apart (approximate). |
| 6 | Fifteen-year forecasts under launch scenarios | **Fully implemented** | Orbital crowding · Forecast to 2041 | Six time-series methods compared on 2017–2026; Holt's linear trend forecast with a 95% interval. The three launch scenarios open from the forecast card's Details. |
| 7 | Orbital capacity and climate change | **Partially implemented** | Atmosphere · Weather and climate | Shown as the published MIT result; not modelled with our own data. |
| 8 | Aluminium oxide from re-entries | **Fully implemented** | Atmosphere · Re-entries | Mass ranges for 'other satellites' are broad assumptions: requires data validation if better masses become available. |
| 9 | Satellite weather observation | **Partially implemented** | Atmosphere · Weather and climate | Weather satellites identified by name in the working list. Launch-day weather vs launch failure (Open-Meteo) is missing: that data was never collected. |

## Not implemented, and why

- **Launch-day weather vs launch failure** (Open-Meteo, listed in the proposal's data sources): the weather data was never collected in notebooks 01 to 04, and this build could not download it. Nothing is shown rather than a guess.
- **Orbital capacity under climate change** is presented as the published MIT result (Parker and Linares 2025), not re-modelled.

## How to read the numbers

| Topic | Numbers | Status | Explanation |
|---|---|---|---|
| Working satellites vs payloads in orbit | 16,927 vs 20,468 | Verified, different measures | 16,927 = CelesTrak active element sets (16,928 rows, one dropped as unpropagatable), 7 Dec 2026. 20,468 = SATCAT payloads still in orbit, working or not, 5 Dec 2026. |
| Re-entries in 2025 | 1,903 vs 1,108 | Verified, one is a subset | 1,903 = all object types with a 2025 decay date. 1,108 = the payloads (satellites) among them. |
| Aluminium oxide in 2025 | ≈ 73 t (26–143 t) | Verified, model estimate | Recomputed from 1,108 payload re-entries, the stated mass ranges and 0.12 kg/kg. Not a measurement. |
| Safe orbital capacity | 50–66% by 2100 | Cited projection | Published result for high-emission scenarios, 200–1,000 km, relative to a year-2000 atmosphere. Not recomputed here. |
| Satellites over Pakistan | 15,508 in 24 h; ≈ 28 at a time | Verified, geometry only | Recomputed with SGP4 at 20 s steps (an earlier export said 9,249): 15,502 foreign satellites plus 6 of Pakistan's own. Says nothing about who receives service. |
| Satellites and internet use | r = 0.37 | Verified, not causal | Weak, and mostly explained by national income. |
| Cable share of traffic | ≈ 99% | Cited, not computed | UN News (2026); TeleGeography (2023) discusses the same claim. Our cable data has routes, not traffic. |

## Corrections made in the redesign

- The old Atmosphere page said re-entries came down "in record numbers" in 2025. Total re-entries peaked in **2022 (2,500)**, when Cosmos 1408 test debris fell back; 2025 (1,903) is lower. What *is* a record in 2025 is satellite (payload) re-entries: 1,108. The text now says that, and `story.py` asserts it on every build.
- The old title page and README said "16,927 working satellites" and elsewhere "20,468 payloads" without saying they differ. Both are now labelled (working list vs catalogue payloads, two days apart).
- The old capacity chart labelled the reference bar "Today"; the study's reference is a year-2000 atmosphere. Relabelled.

## Corrections made after the review (December 2026)

- **2007 and 2009 debris.** SATCAT gives each debris piece the launch date of the object it broke from. The growth chart therefore shows the 2007 Fengyun 1C debris as a step in 1999, and the 2009 collision debris in 1993 and 1997. The event markers at 2007 and 2009 were wrong and were removed; the chart now says this.
- **Ten breakups chart removed.** It grouped debris by launch and named each group after the launch's first payload, so the 2009 collision showed as "Iridium 29" (it was Iridium 33) and two Long March 6A stage breakups showed as "Qianfan-1" and "Yunhai-3".
- **Forecast.** The stock and flow scenarios are replaced on the page by a time-series forecast: six methods (naive, 3-year moving average, weighted moving average, simple exponential smoothing, linear trend, Holt's linear trend) scored on one-step-ahead forecasts for 2017–2026. Holt's method had the lowest RMSE and makes the 2041 forecast with a 95% prediction interval. The scenarios stay in the forecast card's Details.
- **15,502 vs 15,508.** Not a conflict: 15,508 satellites crossed Pakistan in 24 hours, of which 15,502 are foreign and 6 are Pakistan's own.
- **Connectivity on two pages.** Global (what satellites do for us by purpose, who provides the internet satellites, cables vs satellites) and Pakistan. Purpose is assigned from satellite names (`figures.PURPOSE_RULES`); unmatched satellites are counted as other. The treemap, box plot and heatmap tried during the review were replaced by plain bar charts or removed, and the payloads-launched comparison charts were dropped. The donut of satellites above Pakistan stays.
