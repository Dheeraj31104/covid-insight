---
title: COVID Insight Dashboard
emoji: 🌐
colorFrom: blue
colorTo: indigo
sdk: streamlit
sdk_version: 1.32.0
app_file: src/dashboard_app.py
pinned: false
license: mit
---

# COVID Insight: Multi-Source COVID-19 Data Science Project

This repository presents a full data science workflow built on global COVID-19 data. It combines data cleaning, feature engineering, exploratory analysis, KPI construction, and interactive storytelling in a single project that is ready to showcase on GitHub.

The project integrates pandemic cases, deaths, testing, hospital burden, vaccination coverage, policy response, excess mortality, and vaccine sentiment into one analytical framework. The result is an interactive Streamlit dashboard, a country-level KPI table, a set of presentation-ready figures, and a final slide deck.

<p align="center">
  <img src="output/screenshots/dashboard_preview.png" alt="Streamlit dashboard preview" width="100%" />
</p>

<p align="center">
  <img src="output/screenshots/visual_highlights_grid.png" alt="Project visual highlights" width="100%" />
</p>

## Project Snapshot

- Core analysis table covers **521,225** country-date records.
- The dataset spans **237 countries** across **6 continents**.
- Time coverage runs from **2020-01-01** to **2026-02-01**.
- The project builds **6 custom KPI indexes** plus **1 overall resilience score**.
- The repository includes **11 generated figures**, a KPI export, a markdown report, and a PowerPoint presentation.
- The dashboard includes **7 exploration tabs** for overview, waves, health, vaccination, country drill-down, comparison, and open-ended exploration.

## Why This Is a Strong Data Science Project

- It integrates multiple raw datasets instead of relying on a single source table.
- It performs real cleaning and harmonization across dates, country names, and numeric indicators.
- It audits data quality and missingness before analysis.
- It engineers normalized features and composite indexes for cross-country comparison.
- It combines static visual analysis with an interactive dashboard for stakeholder communication.

## Problem Statement

COVID-19 is not a single-metric problem. Case counts alone do not explain pandemic severity, because outcomes also depend on testing capacity, hospital pressure, policy response, vaccination progress, excess mortality, and public willingness to vaccinate.

This project answers a broader question:

**How can we combine multi-source COVID-19 indicators into an interpretable system for comparing pandemic dynamics and country-level resilience?**

## Main Questions

- How did COVID waves differ across continents over time?
- How closely did policy stringency track transmission dynamics?
- Which countries combined strong vaccination coverage with lower mortality burden?
- Where do testing and positivity suggest weak surveillance?
- Which countries appear most resilient when several pandemic indicators are combined?

## Data Used in the Pipeline

The current analysis code actively uses the following files:

| File | Role in project | Records |
|---|---|---:|
| `compact.csv` | Core country-level COVID metrics used for integration and trend analysis | 565,377 |
| `testing.csv` | Testing intensity and smoothed testing metrics | 106,788 |
| `hospital.csv` | Hospital and ICU occupancy indicators | 46,777 |
| `vaccinations_us.csv` | US state vaccination comparison | 54,628 |
| `vaccinations_manufacturer.csv` | Vaccine manufacturer mix over time | 888,360 |
| `excess_mortality_economist.csv` | Estimated excess mortality signals | 55,458 |
| `yougov_composite.csv` | Vaccine willingness and hesitancy survey data | 172 |
| `oxcgrt_policy.csv` | Government policy response data used in the dashboard | 202,760 |

Additional raw files such as `covax.csv`, `google_mobility.csv`, `tracking_r.csv`, `vaccinations_global.csv`, `vaccinations_age.csv`, and `excess_mortality.csv` are stored in the repository but are not part of the current scripted pipeline.

## Methodology

### 1. Data Cleaning and Harmonization

- Standardized date fields across all datasets.
- Selected only real countries for cross-country analysis.
- Removed aggregate `OWID_*` entities from the integrated country view.
- Converted relevant measures into numeric analysis-ready columns.
- Exported a missingness audit to `output/data/data_quality_summary.csv`.

### 2. Country-Level Snapshot Construction

- Sorted each dataset by country and date.
- Pulled the latest non-null value for each metric at the country level.
- Merged testing, hospital, excess mortality, and survey sentiment into the latest country snapshot.

### 3. KPI Engineering

All KPI components are normalized to a **0-100 scale** using Min-Max normalization:

`MinMax(Xi) = 100 * (Xi - min(X)) / (max(X) - min(X))`

The project then builds six analytical indexes:

| KPI | Formula |
|---|---|
| `transmission_risk_index` | `0.5 * cases + 0.3 * reproduction_rate + 0.2 * positivity` |
| `health_system_stress_index` | `0.45 * hospital_occupancy + 0.35 * icu_occupancy + 0.20 * death_pressure` |
| `vaccination_protection_index` | `0.4 * vaccinated + 0.4 * fully_vaccinated + 0.2 * boosters` |
| `response_strength_index` | `0.6 * stringency + 0.4 * testing` |
| `mortality_burden_index` | `0.6 * reported_deaths + 0.4 * excess_mortality` |
| `vaccine_acceptance_index` | `0.6 * willingness + 0.4 * (100 - unwillingness)` |

The final composite score is:

`overall_resilience_index = 0.35 * vaccination_protection + 0.20 * response_strength + 0.15 * vaccine_acceptance - 0.15 * transmission_risk - 0.15 * health_system_stress`

This makes the project more than a descriptive dashboard. It adds a feature-engineered framework for comparing resilience across countries.

### 4. Visual Analytics

The batch analysis script generates 11 figures:

1. `01_cases_by_continent.png`
2. `02_data_missingness.png`
3. `03_stringency_vs_r.png`
4. `04_vaccination_vs_deaths.png`
5. `05_testing_vs_positivity.png`
6. `06_hospital_heatmap.png`
7. `07_excess_vs_reported.png`
8. `08_vaccine_acceptance.png`
9. `09_us_vaccination_extremes.png`
10. `10_manufacturer_mix.png`
11. `11_resilience_index.png`

## Dashboard Features

The Streamlit dashboard in `src/dashboard_app.py` turns the analysis into an interactive exploration tool.

- **Overview:** continent-level case waves and an animated global spread map.
- **Pandemic Waves:** wave timeline, testing vs positivity, and excess mortality comparison.
- **Healthcare and Mortality:** hospital occupancy heatmap, KPI scatterplot, and continent KPI comparison.
- **Vaccinations:** resilience ranking, vaccine acceptance, US state vaccination extremes, and manufacturer mix.
- **Country Deep Dive:** country trends, radar profile, policy vs reproduction timeline, and KPI table.
- **Compare:** head-to-head country battle and a metric leaderboard.
- **Explore:** vaccination race, policy effectiveness, correlation explorer, resilience atlas, and COVID arrival map.

The interface uses a light theme and a colorblind-safe palette for accessibility and presentation quality.

## Key Results From the Current Output

- Highest overall resilience: **China, Chile, United Arab Emirates, Qatar, Bhutan**
- Lowest overall resilience: **Cameroon, Gabon, Burundi, Madagascar, Yemen**
- Highest mortality burden: **Bulgaria, Peru, North Macedonia, Bosnia and Herzegovina, Croatia**
- Strongest vaccination protection: **Gibraltar, Chile, Nauru, Cook Islands, Brunei**
- Weakest vaccine acceptance signal: **Burundi, Yemen, Papua New Guinea, Madagascar, Congo**

These rankings are driven by the latest available values in the local datasets and should be interpreted as analytical summaries, not policy judgments.

## Repository Structure

```text
.
├── src/
│   ├── covid_viz_project.py
│   ├── dashboard_app.py
│   └── build_final_presentation.py
├── output/
│   ├── data/
│   │   ├── country_kpi_indexes.csv
│   │   └── data_quality_summary.csv
│   ├── figures/
│   │   └── 11 generated project figures
│   ├── screenshots/
│   │   ├── dashboard_preview.png
│   │   └── visual_highlights_grid.png
│   ├── project_report.md
│   └── COVID_Insight_Final_Presentation.pptx
├── .streamlit/
│   └── config.toml
├── compact.csv
├── testing.csv
├── hospital.csv
├── vaccinations_us.csv
├── vaccinations_manufacturer.csv
├── excess_mortality_economist.csv
├── yougov_composite.csv
├── oxcgrt_policy.csv
└── README.md
```

## How to Run the Project

### 1. Create an environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy matplotlib plotly streamlit
```

### 2. Regenerate the analysis outputs

```bash
python3 src/covid_viz_project.py
```

This regenerates:

- `output/data/country_kpi_indexes.csv`
- `output/data/data_quality_summary.csv`
- `output/project_report.md`
- all figures in `output/figures/`

### 3. Launch the interactive dashboard

```bash
streamlit run src/dashboard_app.py
```

### 4. Optional: rebuild the presentation deck

```bash
python3 src/build_final_presentation.py
```

Important note: the slide builder currently references a local PowerPoint template path in `src/build_final_presentation.py`:

`PROPOSAL_PPT = /Users/dheerajkaranam/Downloads/DATA_VIZ_Final_Proposal (1).pptx`

If you want to regenerate the slide deck on another machine, update that path first.

## Outputs Included in This Repository

- `output/data/country_kpi_indexes.csv`: final country-level KPI table
- `output/data/data_quality_summary.csv`: missingness and dtype summary
- `output/project_report.md`: generated write-up of the project phases and findings
- `output/COVID_Insight_Final_Presentation.pptx`: slide deck for final presentation
- `output/figures/`: all exported figures used for analysis and presentation
- `output/screenshots/`: README-friendly dashboard preview and project visual gallery

## Limitations

- Some important fields have meaningful missingness, especially hospital, ICU, booster, and HDI-related columns.
- Latest available values do not always come from the exact same date across every source.
- The overall resilience score is a custom analytical design choice, not an official epidemiological benchmark.
- Several raw files are archived in the repo but not yet wired into the scripted workflow.
- The presentation generator is partly tied to a local template path.

## Tech Stack

- Python
- Pandas
- NumPy
- Matplotlib
- Plotly
- Streamlit
- python-pptx

## Data Source Families

- Our World in Data COVID-19 datasets
- Oxford COVID-19 Government Response Tracker
- Economist excess mortality dataset
- YouGov vaccine sentiment survey data

## Project Value

This project demonstrates the complete arc of a data science deliverable:

- raw data ingestion
- cleaning and audit
- feature engineering
- KPI design
- exploratory analysis
- interactive visualization
- communication through reports and slides

If you are reviewing this repository as a portfolio project, the strongest parts are the multi-source data integration, the KPI engineering framework, and the way the dashboard turns analysis into a usable storytelling tool.
