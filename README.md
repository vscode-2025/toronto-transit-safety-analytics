<<<<<<< HEAD
# Toronto Transit Safety Analytics

An academic geospatial analytics prototype developed from the TPS × RBAC Winter 2026 Case Competition codebase. This portfolio refactor integrates historical reported incident records, transit stop locations and citywide event dates into an interactive decision-support application. It is not an official TPS or TTC system, a real-time alerting system, or a prediction of personal safety.

## Quick start (Python 3.10+)
=======
# Toronto Transit Safety Observatory

**Geospatial Analytics | Decision Support | Interactive Data Visualization**

An interactive analytics platform designed to explore historical incident patterns around Toronto's public transit network and support evidence-based urban safety research.

Originally developed as part of the Toronto Police Service × Rotman Business Analytics Club Case Competition, this project has been independently refactored into a modular analytics application with improved data validation, explainable metrics, automated testing, and a redesigned user interface.

## Business Problem

Understanding the spatial and temporal distribution of reported incidents near public transit infrastructure can help urban planning and public safety stakeholders identify historical patterns and prioritize further investigation.

This project explores three key questions:

- How are historical incidents distributed around transit infrastructure?
- How do reported incident patterns vary over time and across observation periods?
- How can historical incident intensity and severity be summarized through transparent, interpretable indicators?

## Key Features

- **Geospatial Analytics:** Nearest-stop matching using Haversine distance and BallTree spatial indexing.
- **Interactive Dashboard:** Configurable filters, geographic visualization, KPI summaries, and analytical charts.
- **Temporal Analysis:** Exploration of historical incident distributions and reporting patterns.
- **Event-Day Comparison:** Comparison of incident frequency across event and non-event observation days.
- **Explainable Risk Scoring:** Configurable indicators combining historical incident intensity and severity.
- **Data Quality Controls:** Input validation, missing-value handling, coordinate checks, and explicit data-loading errors.
- **Reproducible Demo:** Synthetic datasets that allow users to explore the application without accessing original case competition data.

## Technology Stack

| Layer | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Spatial Analytics | Scikit-learn, BallTree, Haversine |
| Visualization | Folium, Altair, OpenStreetMap |
| Application | Streamlit |
| Testing | Pytest |
| Version Control | Git, GitHub |

## System Architecture

Data Sources → Data Validation → Spatial Matching → Feature Engineering → Analytics & Scoring → Interactive Dashboard

The application separates data processing, analytical calculations, and visualization into independent modules to improve maintainability and reproducibility.

## Project Structure

```text
toronto-transit-safety-analytics/
├── .streamlit/
│   └── config.toml
├── data/
│   └── demo/
├── tests/
│   └── test_analytics.py
├── analytics.py
├── app_streamlit.py
├── crime_around_stops.py
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
└── README.md
```

## Getting Started

Clone the repository:

```bash
git clone https://github.com/vscode-2025/toronto-transit-safety-analytics.git
cd toronto-transit-safety-analytics
```

Create a virtual environment and install dependencies:
>>>>>>> d52c289155da558079653508bfb6c301f6a9aef6

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
<<<<<<< HEAD
python -m streamlit run app_streamlit.py
```

Select **Synthetic demo** in the sidebar. All demo records and stop names are fictional; coordinates are illustrative. No external data download or Git LFS is required for the demo. The OpenStreetMap base map does not require an API key, but map tiles and Leaflet assets require internet access.

## Data workflow

1. Validate and load incident records and GTFS stops.
2. Filter by date, police division and incident category.
3. Match each record to its nearest stop within a configurable distance using Haversine distance and BallTree.
4. Aggregate matched records by period and stop; calculate a relative intensity/severity score.
5. Explore an interactive aggregate map, historical counts, hourly distributions and citywide event-date comparisons.

The time view shows periods with no linked records as zero and identifies excluded unknown hours.
The event view compares per-day averages for a selected stop after coverage is confirmed; it also
provides an all-stops table and download. The methodology view presents the analysis steps and
limitations side by side.

### Upload mode

- **Stops:** CSV/TSV with `stop_id`, `stop_name`, `stop_lat`, `stop_lon`. Identifiers must be unique.
- **Incidents:** CSV/TSV with latitude, longitude, division and an occurrence or report date. Supported aliases are in `load_crime`. Optional category columns: `MCI`, `crime_type`, `MCI_CATEGORY`. Optional hour columns: `OCC_HOUR` or `REPORT_HOUR` (matched to date source).
- **Events:** Optional CSV with a `date` column or City event JSON with `event_dates` lists. Confirm incident and event calendar coverage before computing comparisons. Absence of a recorded event is treated as a non-event day only after this confirmation.

Potential original sources: Toronto Police Service Major Crime Indicators, TTC GTFS stops, and City of Toronto Festivals and Events. Obtain the files from their authorized sources, check licenses and document dataset versions and coverage. Do not commit restricted or identifiable information. No original datasets are included here.

## Metric definitions and limitations

- A matched record is one source row assigned to the closest stop within the radius. It need not represent a unique incident or an event occurring on transit property. Deduplication and any location obfuscation must be assessed on the actual data.
- Linkage share is the number of matched records divided by the number of records remaining after the current date, division and incident-type filters.
- Intensity uses incident row counts normalized within the current selection. Because all stops use the same analysis window, scaling counts by a shared duration does not change min-max rankings.
- Severity uses mean heuristic weights for known categories (assault/robbery = 3; break and enter/auto theft = 2; theft over = 1). Unknown categories are not imputed; known-category coverage is shown. Scores are unavailable when no severity evidence exists and severity weight is positive.
- Score = weighted normalized intensity + weighted normalized severity (default 70/30). The scale is relative to stops with matched records under the current filters. It is not a probability, exposure-adjusted rate, or calibrated risk measure; weights and score bands are illustrative. A constant component becomes zero.
- Event-date averages divide incident counts by all dates in the corresponding group, including dates with zero recorded incidents. A group with no dates has an undefined average. Citywide event dates do not establish geographic exposure, causation, or statistical significance.
- Hourly charts exclude unknown hours and disclose whether dates use occurrence or report time. Dates with no time information are not assigned to midnight. Verify source timezone and timestamp formats before using real data.
- Maps default to aggregate stop markers. Period layers show cumulative counts; risk score uses the full selected window rather than the individual layer. Map tile rendering requires network access.

## Repository structure

```text
app_streamlit.py          Streamlit portfolio interface
crime_around_stops.py    Merged geospatial backend (v1 base + v2 hourly function)
analytics.py             Relative score and event-date metrics
requirements.txt         Runtime dependencies
requirements-dev.txt     Test dependency
.gitignore               Local files and secrets exclusions
data/demo/               Small synthetic example datasets
tests/test_analytics.py  Backend regression tests
```

## Tests
=======
```

Launch the application:

```bash
python -m streamlit run app_streamlit.py
```

Open `http://localhost:8501` in your browser and select the synthetic demo dataset.

## Testing
>>>>>>> d52c289155da558079653508bfb6c301f6a9aef6

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

<<<<<<< HEAD
The backend tests cover nearest-stop matching and aggregation, zero-incident-day denominators, unknown-hour handling, risk score ranges, map rendering, Git LFS pointer errors and report/occurrence time separation. The original full dataset and browser-based Streamlit execution have not been validated in this refactor environment.

## Refactor notes and next steps

- v1 map extension points for rolling trends and two-hour spikes are retained in the backend, but the original calculation logic is not available in the supplied files. These are not active features in the new UI.
- The original optional stop-times enrichment remains available in the backend/CLI but is not connected to the new UI. The original event-location overlay is not included in the new UI.
- The original GTFS calendar-exception comparison is not used as a citywide event proxy.
- Next: verify real datasets and permissions, add input schema tests and deduplication, verify timezones, restore event-location/stop-times views if useful, evaluate ridership exposure, and capture verified screenshots. Pin dependency versions after validating the local runtime.

## Acknowledgements

Based on a collaborative academic case competition project. Confirm team attribution and permission to publish any shared code or data before making this repository public. No claim of production deployment, competition placement, or individual authorship of all original components is made here.
=======
Automated tests cover core analytical logic, spatial matching, missing time values, event-day denominators, risk scoring, and data-loading validation.

## Data Sources

The original research project was designed around:

- Toronto Police Service Major Crime Indicators
- Toronto Transit Commission GTFS transit data
- City of Toronto festival and event information

The current repository includes synthetic demonstration data. Original datasets are not distributed as part of this release.

## Methodological Limitations

- Geographic proximity does not establish that an incident occurred on transit property.
- Historical incident counts are not adjusted for passenger volume or population exposure.
- Relative risk scores are descriptive indicators, not predictions of future incidents or individual safety.
- Event-day comparisons do not establish causal relationships.
- Synthetic demonstration results do not represent actual conditions in Toronto.

## Development Roadmap

- [x] Consolidate legacy analytical modules
- [x] Improve data validation and metric definitions
- [x] Introduce automated backend testing
- [x] Redesign the Streamlit dashboard
- [x] Provide reproducible synthetic demonstration data
- [ ] Validate results against authorized historical datasets
- [ ] Expand temporal and scenario analysis
- [ ] Deploy an online portfolio demonstration

## Author

Ce (Vicky) Shen

Master of Management Analytics — Rotman School of Management, University of Toronto

Interests: Data Analytics, Applied AI, Decision Intelligence, and Data Product Development.

Acknowledgements

The original project originated from a collaborative academic case competition. This repository represents a subsequent portfolio-oriented refactoring of the application.

This is an independent educational and research prototype. It is not an official Toronto Police Service or Toronto Transit Commission product and is not intended for operational safety decisions.
>>>>>>> d52c289155da558079653508bfb6c301f6a9aef6
