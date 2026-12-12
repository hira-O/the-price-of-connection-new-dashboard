# The Price of Connection

Data visualization semester project (DS 360, BSDS-F-24-A, Air University Islamabad, Dr. Faiza Qamar).
Satellites connect us, and that connection has a price: an interactive dashboard on satellite connectivity,
Pakistan's place in orbit, orbital crowding and the atmospheric cost of re-entries.

**Group OrbitX:** Malaika Salam (241963) · Hira Naseer (242856) · Malaika Noor (241984)

This is the final, merged version of the two dashboards the group built. Python does all the data work and draws
every chart with Plotly; React (Next.js) only lays the charts out, like a Power BI report.

## How it fits together

```
notebooks/01 to 03        stage 1   collect, clean and reduce the raw sources (Colab), export JSON to data/exports/
backend/pipeline/         stage 2   validate every table (49 checks), re-derive orbits with SGP4, write backend/data/processed/
backend/viz/              stage 3   theme.py (colours, encodings), figures.py (every Plotly chart),
                                    story.py (headlines and KPIs), design.py (What / Why / How note for every chart)
backend/api/main.py       stage 4   FastAPI: serves figures, KPIs and story text as JSON
app/                      stage 5   Next.js + React dashboard
```

## The story: one investigation in three chapters

This repository is the redesigned version of the dashboard (light theme, one screen per page). The original stays in
`hira-o/thepriceofconnection` and its live site is unchanged.

Each page is a dashboard that fits one desktop screen (about 1440 × 900): a header with the question and three
numbers, a grid of chart cards, and a one-line takeaway. Longer explanations open in a "Details" panel on each card
instead of making the page scroll.

| Page | Question | Cards |
| --- | --- | --- |
| Overview | Satellites connect us. But what is the hidden price of that connection? | Live 3D globe, four numbers, the three chapters |
| 1 Connectivity · Global | Who runs the world's working satellites? | Treemap of constellations, payloads by owner country, working satellites by orbit class |
| 1 Connectivity · Pakistan | Pakistan's satellites, and how Pakistan compares | Live map of Pakistan's satellites, peer-country stacked bars, launch timeline, mission types, donut of satellites overhead by constellation |
| 1 Connectivity · Cables | Do cables or satellites carry the internet? | Traffic share, cable map, internet use by cable landings (box plot) |
| 2 Orbital crowding · Orbit today | How crowded is orbit? | Growth since 1957, altitude × launch-year heatmap, what is in orbit, objects added and removed each year |
| 2 Orbital crowding · Forecast | How many objects by 2041? | Six time-series methods scored on 2017–2026; Holt's linear trend forecast with 95% interval (`backend/viz/forecast.py`) |
| 3 Atmosphere · Re-entries | What happens when satellites come down? | Re-entries by type with Starlink split out, aluminium oxide with range |
| 3 Atmosphere · Climate | Weather satellites and climate change | Weather-observation satellites, orbital capacity under climate change |
| Conclusion | What the evidence shows | Four findings (incl. climate), three small multiples, limits |
| Methods | How the evidence was produced | Tabs: six stages, statistical techniques, how to read the numbers, proposal audit, quality checks, sources |

Text lives in `backend/viz/story.py`; every number in it is computed from the processed data.
Old links (`#space`, `#pakistan`, `#connected`, `#future`, `#reduction`, `#home`) still open the matching page.
The proposal audit is in `docs/proposal_audit.md` and on the Methods page.

## Encoding rules (`backend/viz/theme.py`)

1. The comparison that answers the question goes on position on a common scale.
2. Bars (length) for amounts, and **every bar and area axis starts at zero** (enforced for all charts in `figures.build`). No pies, no 3D bars.
3. Hue only for identity, in one fixed order: blue, orange, aqua, yellow, then grey for "other".
4. One hue from light to dark for ordered amounts; blue, grey and orange for signed values (red is kept for alerts).
5. Focus and context: what the finding is about keeps its colour, the rest turns grey.
6. Pakistan is always green (#0b7a3b), and nothing else is green.
7. 3D only where the third axis is real data (the globe; perigee, apogee and inclination; principal components).
8. Animation only where time is the variable.

## Run it

You need Python 3.10 or newer and Node.js 20 or newer.

**Quick (no Python server, also the presentation-day backup)**

```
cd app
npm install
npm run dev            # reads the exported JSON in app/public/api
```

Open http://localhost:3000.

**With the live Python API (two terminals)**

```
pip install -r backend/requirements.txt
python -m backend.export_static                      # rebuild app/public/api after changing a chart
uvicorn backend.api.main:app --reload --port 8000    # serve the same JSON live
```

```
cd app
NEXT_PUBLIC_API_URL=http://localhost:8000/api npm run dev      # Windows PowerShell: $env:NEXT_PUBLIC_API_URL="http://localhost:8000/api"; npm run dev
```

`npm run export` builds a static site in `app/out` that any web server can host.

**Re-running the whole pipeline**

```
jupyter nbconvert --to notebook --execute notebooks/04_story_tables.ipynb   # the 13 story tables, from the exports of 01 to 03
python backend/pipeline/basemap.py           # coastlines and the Pakistan border
python backend/pipeline/clean_validate.py    # about a minute: checks, SGP4 runs, processed data
python -m backend.export_static
```

`clean_validate.py` reads the notebook exports in `data/exports/`. Notebooks 01 to 03 make most of them; notebook 04
builds the rest (scenarios, Sankey, orbit and country clusters, outliers, Pakistan's satellites and a few more) from
those exports alone, so it needs no download.

## How the slicers work

Python tags each trace with what it shows (`meta.type`, `meta.group`) and each time chart with its year axis (`layout.meta.yearAxis`).
The React slicers only hide traces and set axis ranges, so colours, order and annotations always stay exactly as Python built them.
A slicer that does not apply to a page is greyed out, as with Power BI's "edit interactions".

## Notebooks

| Notebook | Owner | Sources |
| --- | --- | --- |
| `01_satcat_base_table.ipynb` | Malaika Noor | CelesTrak SATCAT (shared base table used by everyone) |
| `02_connectivity.ipynb` | Hira Naseer | CelesTrak GP elements, World Bank internet users, TeleGeography cables |
| `03_atmosphere_launches.ipynb` | Malaika Salam | SATCAT re-entries, Kaggle space missions, published research factors |
| `04_story_tables.ipynb` | Group | Exports of `01` to `03` only: flows, scenarios, shells, Sankey, K-means, PCA, outliers, country clusters |

Run `01` first: `02` and `03` read `data/processed/satcat_clean.csv`. Run `04` last.
