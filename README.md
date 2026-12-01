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

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Launch the application:

```bash
python -m streamlit run app_streamlit.py
```

Open `http://localhost:8501` in your browser and select the synthetic demo dataset.

## Testing

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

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
