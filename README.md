# Toronto Transit Safety Analytics

An academic geospatial analytics prototype developed from the TPS × RBAC Winter 2026 Case Competition codebase. This portfolio refactor integrates historical reported incident records, transit stop locations and citywide event dates into an interactive decision-support application. It is not an official TPS or TTC system, a real-time alerting system, or a prediction of personal safety.

## Quick start (Python 3.10+)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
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

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The backend tests cover nearest-stop matching and aggregation, zero-incident-day denominators, unknown-hour handling, risk score ranges, map rendering, Git LFS pointer errors and report/occurrence time separation. The original full dataset and browser-based Streamlit execution have not been validated in this refactor environment.

## Refactor notes and next steps

- v1 map extension points for rolling trends and two-hour spikes are retained in the backend, but the original calculation logic is not available in the supplied files. These are not active features in the new UI.
- The original optional stop-times enrichment remains available in the backend/CLI but is not connected to the new UI. The original event-location overlay is not included in the new UI.
- The original GTFS calendar-exception comparison is not used as a citywide event proxy.
- Next: verify real datasets and permissions, add input schema tests and deduplication, verify timezones, restore event-location/stop-times views if useful, evaluate ridership exposure, and capture verified screenshots. Pin dependency versions after validating the local runtime.

## Acknowledgements

Based on a collaborative academic case competition project. Confirm team attribution and permission to publish any shared code or data before making this repository public. No claim of production deployment, competition placement, or individual authorship of all original components is made here.
