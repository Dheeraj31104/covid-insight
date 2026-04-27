# COVID Insight — Final Report

A complete record of the project's data, methodology, analysis, and outputs. This document covers the six-phase pipeline that takes 14 raw COVID-19 datasets through cleaning, exploratory analysis, presentation visualization, per-country dashboard reproduction, a KPI walkthrough, and a full-fidelity Plotly replica of the Streamlit dashboard — and consolidates every finding and limitation along the way.

---

## Executive Summary

The project answers one question: **how can we combine multi-source COVID-19 indicators into an interpretable system for comparing pandemic dynamics and country-level resilience?**

Fourteen raw CSVs across seven data families (cases/deaths, mortality audit, vaccinations, policy response, hospital load, mobility, sentiment) are loaded, cleaned, and analyzed in a deterministic pipeline. The analytical outputs are:

- **521,225** country-date records harmonized across **237 countries** and **6 continents**
- **6 engineered KPI indexes** plus **1 overall resilience score**
- **20+ static figures** across presentation, EDA, and per-country views
- **Top 5 most resilient:** China, Chile, United Arab Emirates, Qatar, Bhutan
- **Top 5 highest mortality burden:** Bulgaria, Peru, North Macedonia, Bosnia and Herzegovina, Croatia

The work is reproducible end-to-end — each phase is a notebook that takes Phase 1's cleaned CSVs as input and writes its outputs to a known location.

---

## 1. Project Overview

### 1.1 Problem statement

COVID-19 is not a single-metric problem. Case counts alone don't explain pandemic severity, because outcomes also depend on testing capacity, hospital pressure, policy response, vaccination progress, excess mortality, and public willingness to vaccinate. A country can look "successful" on cases while suffering high excess mortality from an overwhelmed hospital system, or look successful on vaccination while having low public acceptance.

This project integrates eight COVID data families into one analytical framework, engineers six dimension-specific KPIs, and produces a composite resilience score so any two countries can be compared on the same scale.

### 1.2 Datasets used

| File | Records | Role |
|---|---:|---|
| `compact.csv` | 565,377 | Integrated country-date panel — cases, deaths, vaccination, policy, demographics |
| `oxcgrt_policy.csv` | 202,760 | Oxford Government Response Tracker (30 indicators + 3 composite indexes) |
| `vaccinations_manufacturer.csv` | 888,360 | Cumulative doses by country × manufacturer × date |
| `excess_mortality_economist.csv` | 55,458 | Economist model daily excess deaths with 95% CI |
| `excess_mortality.csv` | (var.) | OWID age-stratified excess mortality |
| `vaccinations_global.csv` | (var.) | Country-level vaccination time series |
| `vaccinations_us.csv` | 54,628 | US state-level vaccinations |
| `vaccinations_age.csv` | (var.) | Vaccination coverage by age group |
| `testing.csv` | 106,788 | Testing volume + 7-day smoothed |
| `hospital.csv` | 46,777 | Hospital + ICU occupancy and admissions |
| `tracking_r.csv` | (var.) | Modeled reproduction rate with 65% / 95% CIs |
| `google_mobility.csv` | (var.) | % change in visits to 6 place categories vs baseline |
| `covax.csv` | 172 | COVAX delivery / donation / announcement allocations |
| `yougov_composite.csv` | 172 | Vaccine sentiment survey composite |

Time coverage: **2020-01-01 → 2026-02-01** across the largest files.

---

## 2. Pipeline Architecture

Six notebooks in `output/`, each a self-contained phase. The previous phase's output is the next phase's input.

```
[14 raw CSVs in project root]
            ↓
┌────────────────────────────────────────────────────┐
│ Phase 1 — 01_data_cleaning.ipynb                   │
│   per-dataset clean → output/eda/cleaned/*.csv     │
└──────────────────────┬─────────────────────────────┘
                       ↓
┌────────────────────────────────────────────────────┐
│ Phase 2 — eda_all_datasets.ipynb                   │
│   histograms / boxplots / Pearson / pairplots /    │
│   dataset-specific plots + interpretation report   │
└──────────────────────┬─────────────────────────────┘
                       ↓
┌────────────────────────────────────────────────────┐
│ Phase 3 — 03_presentation_plots.ipynb              │
│   11 polished cross-dataset figures (PNG)          │
└──────────────────────┬─────────────────────────────┘
                       ↓
┌────────────────────────────────────────────────────┐
│ Phase 4 — 04_country_dashboard_plots.ipynb         │
│   9 per-country charts for US, India, Germany      │
└──────────────────────┬─────────────────────────────┘
                       ↓
┌────────────────────────────────────────────────────┐
│ Phase 5 — 05_kpi_calculation.ipynb                 │
│   step-by-step KPI walkthrough + sanity check      │
│   → output/data/kpi_walkthrough.csv                │
└──────────────────────┬─────────────────────────────┘
                       ↓
┌────────────────────────────────────────────────────┐
│ Phase 6 — 06_dashboard_replica_notebook.ipynb      │
│   all 22 Plotly dashboard charts in one notebook   │
│   → output/figures/dashboard/*.png (with kaleido)  │
└────────────────────────────────────────────────────┘
```

| Phase | Notebook | Outputs |
|---|---|---|
| 1 | [01_data_cleaning.ipynb](01_data_cleaning.ipynb) | `output/eda/cleaned/<name>_clean.csv` × 14 |
| 2 | [eda_all_datasets.ipynb](eda_all_datasets.ipynb) | `output/eda/<dataset>/*.png` (histograms, boxplots, correlation, pairplot, dataset-specific) |
| 3 | [03_presentation_plots.ipynb](03_presentation_plots.ipynb) | 11 PNGs in `output/figures/` |
| 4 | [04_country_dashboard_plots.ipynb](04_country_dashboard_plots.ipynb) | 9 PNGs in `output/figures/countries/` |
| 5 | [05_kpi_calculation.ipynb](05_kpi_calculation.ipynb) | `output/data/kpi_walkthrough.csv`, `output/figures/kpi_distributions.png` |
| 6 | [06_dashboard_replica_notebook.ipynb](06_dashboard_replica_notebook.ipynb) | 22 interactive Plotly figures + PNGs in `output/figures/dashboard/` |

The index notebook [eda.ipynb](eda.ipynb) provides a single-page overview pointing at each phase.

---

## 3. Phase 1 — Data Cleaning

### 3.1 Methodology

Each of the 14 raw CSVs goes through the same cleaning template, with dataset-specific tweaks:

1. **Date parsing** — `pd.to_datetime(..., errors='coerce')` on every `date` / `time` column
2. **Duplicate removal** — exact duplicate rows dropped
3. **OWID aggregate filter** — rows where the country starts with `OWID_` (continents, income groups, World total) removed for files where they exist (`compact`, `excess_mortality`, `vaccinations_global`)
4. **Type coercion** — policy indicators forced to numeric (some raw OXCGRT cells had text flags); year cast to integer in COVAX
5. **Categorical casting** — `age_group` (vaccinations_age) and `vaccine` (vaccinations_manufacturer) cast to ordered categories
6. **Fully-null column drop** — columns with 100% NaN (e.g. `human_development_index` in compact) removed
7. **Forward-fill of cumulative metrics** — `total_cases`, `total_deaths`, vaccination totals forward-filled within country to patch single-day reporting gaps (correct for monotonic metrics)
8. **Save** — cleaned dataframe written to `output/eda/cleaned/<name>_clean.csv`

### 3.2 Per-dataset cleaning summary

| Dataset | Specific cleaning applied |
|---|---|
| `compact` | drop OWID_*, drop `human_development_index` (100% null), parse `date`, ffill cumulative totals |
| `covax` | cast `year` to Int64, drop dupes |
| `excess_mortality` | drop OWID_* entities, parse `date`, drop fully-null columns |
| `excess_mortality_economist` | parse `date` only — model imputes missing data |
| `google_mobility` | parse `date`, coerce `trend` to numeric, drop null-trend rows |
| `hospital` | parse `date`, ffill `country_code` within country |
| `oxcgrt_policy` | coerce all `c*`/`e*`/`h*`/`v*` columns to numeric, parse `date` |
| `testing` | parse `date`, drop rows where all test columns are null |
| `tracking_r` | parse `date`, drop null-`r` rows |
| `vaccinations_age` | parse `date`, cast `age_group` to category |
| `vaccinations_global` | drop OWID_*, parse `date`, drop fully-null columns |
| `vaccinations_manufacturer` | parse `date`, cast `vaccine` to category |
| `vaccinations_us` | drop national rollup ('United States'), parse `date` |
| `yougov_composite` | parse `date`, drop dupes (minimal cleaning needed) |

### 3.3 Cleaning observations

- **Data quality is geographic.** Hospital, ICU, age-stratified vaccination, and excess-mortality reporting concentrate in Europe + a few Americas. Cross-country comparisons on these metrics are biased toward high-income outcomes.
- **OWID aggregates would double-count if not filtered.** The same row could appear as 'Germany' AND 'OWID_EUR' AND 'OWID_HIC' AND 'OWID_WRL'.
- **Policy indicators are bimodal at endpoints.** Governments tended to be at 0 or max stringency, not in the middle. This is a feature of the OXCGRT scale, not a data quality issue.
- **`human_development_index` is 100% null** in the snapshot — drop, don't try to fill.

---

## 4. Phase 2 — Exploratory Data Analysis

### 4.1 Methodology

Each of the 14 cleaned CSVs gets the same five-step EDA template, with interpretive markdown after every plot cell:

1. **Load + inspect** (shape, dtypes, memory)
2. **Univariate** — histograms (log-y where skewed) + boxplots + IQR-based outlier table
3. **Bivariate** — Pearson correlation heatmap + seaborn pairplot on top-populated numerics (sampled to 5,000 rows where needed)
4. **Dataset-specific** — time-series, top-entity bar, age-stratified boxplot, manufacturer share, etc.
5. **Memory release** — `del df; gc.collect()` so all 14 datasets coexist in one kernel session

### 4.2 Cross-dataset patterns

**Univariate patterns that repeat:**
- Heavy right skew on every count column (cases, deaths, doses, tests, hospital admissions). Log transforms required for sensible histograms.
- IQR outlier rates are 5-20% on count columns — these are wave peaks, not data-quality problems. IQR fences are not a useful filter for pandemic dynamics.
- Per-capita / per-100 normalizations tighten distributions considerably — preferred form for cross-country work.
- Bimodal policy-indicator distributions — governments tended to be at 0 or max, not in the middle.
- Reproduction rate concentrates near 1.0 — the epidemiological attractor is visible across every country.

**Cross-dataset patterns:**
- Waves are synchronized at the continent scale (spring 2020 Europe, winter 2020-21 NH, mid-2021 Delta, early-2022 Omicron) but country-level timing varies by weeks.
- Policy-stringency and mobility inversely track each other — but with country-specific lag structures.
- Vaccination coverage is the strongest single predictor of post-2021 mortality, but the relationship is confounded by pre-vaccine wave burden.
- Manufacturer mix reflects geopolitical blocs more than efficacy: Western countries cluster around Pfizer/Moderna/AstraZeneca; Chinese blocs around Sinovac/Sinopharm.
- Vaccination-age gradient is universal: older bands reach higher coverage faster everywhere.
- Excess mortality tracks reported COVID deaths closely in high-reporting countries and diverges massively in low-reporting countries — the gap *is* the data-quality signal.
- US state vaccination geography mirrors political geography; the same 30-point spread appears across the CDC's own data.
- Vaccine willingness (YouGov) correlates only weakly with actual coverage — supply, policy, and access matter as much as public sentiment.

### 4.3 Per-dataset highlights

- **compact:** four visible global waves; Europe + South America carry highest deaths/M medians; Africa/Oceania lowest (but Africa's number reflects under-reporting)
- **covax:** top-20 per-capita recipients dominated by small island states + LMICs — COVAX targeting visible
- **excess_mortality:** Bulgaria, North Macedonia, Serbia, Romania consistently top the cumulative-excess-per-million ranking
- **excess_mortality_economist:** CI band narrowness is itself a data-quality indicator — narrow for US/UK, wide for sub-Saharan Africa
- **google_mobility:** workplaces/transit/retail correlate 0.7-0.9 (move together); residential is the negative mirror; parks is weather-driven
- **hospital:** small European countries dominate peak ICU/M ranking due to per-million normalization on small denominators
- **oxcgrt_policy:** all five major-country stringency curves converge on low end by 2023; China holds high into 2022
- **testing:** Denmark, UAE, Austria, UK lead in tests-per-thousand — proxy for surveillance quality
- **tracking_r:** R distribution centers at 1.0 (epidemiological attractor); CI widths flag low-data countries
- **vaccinations_age:** universal age gradient (elderly higher coverage); 5-11 band most variable cross-country
- **vaccinations_global:** raw / interpolated / rolling variants correlate near 1.0 — pick one family for modeling
- **vaccinations_manufacturer:** stacked share over time tracks vaccine-history milestones (Pfizer/AZ early, Sinovac mid-2021, Moderna/J&J late 2021, Novavax 2022)
- **vaccinations_us:** Northeast/West Coast lead, Mountain/South lag; 30-point state spread
- **yougov_composite:** willingness/unwillingness correlate −0.7 to −0.9; uncertainty is a partially distinct state

---

## 5. Phase 3 — Presentation Plots

Eleven publication-quality cross-dataset figures saved to `output/figures/`. These are designed for a slide deck or report; they coexist with the project's existing 11 numbered figures (`01_*.png` through `11_*.png`) without name collisions.

| File | What it shows |
|---|---|
| `wave_timeline_global.png` | Global daily new cases + deaths on twin axes, with Alpha/Delta/Omicron annotations |
| `continent_case_waves.png` | Continent-level wave lines — who led each wave, when they peaked |
| `vax_vs_deaths_scatter.png` | Per-country scatter; size = population, color = continent, extreme countries labeled |
| `excess_vs_reported_scatter.png` | Reported vs modeled-excess deaths per 100k with y=x reference; above the line = under-reported |
| `stringency_heatmap.png` | Country × month matrix of stringency for the 30 most-persistent-strict countries |
| `hospital_stress_top15.png` | Peak ICU per million for top 15 countries (small-population European states dominate) |
| `testing_vs_positivity.png` | Log-x scatter; surveillance quality at a glance — high tests + low positivity = good |
| `manufacturer_share_over_time.png` | Stacked area showing vaccine-mix evolution from Pfizer/AZ → Sinovac → Moderna/J&J → Novavax |
| `us_state_vax_ranking.png` | Top-10 leaders + bottom-10 laggards, side by side |
| `acceptance_vs_coverage.png` | YouGov willingness vs actual coverage — Japan as the high-coverage / low-stated-willingness exception |
| `resilience_top20.png` | Top 20 countries by overall resilience index (China, Chile, UAE, Qatar, Bhutan top 5) |

---

## 6. Phase 4 — Country Dashboard Plots

Recreates the per-country charts from `src/dashboard_app.py` for **United States, India, Germany** as static figures. Saved to `output/figures/countries/`.

The country list is a single editable variable at the top of the notebook (`COUNTRIES = ['United States', 'India', 'Germany']`); changing it adapts every plot.

| File | What it shows |
|---|---|
| `cases_deaths_timeline.png` | Per-country twin-axis (cases + deaths) timeline |
| `vaccination_progress.png` | Per-country vax / fully-vax / boosters as % population |
| `stringency_vs_r.png` | Per-country twin-axis (stringency + R) timeline with R=1 reference |
| `r_with_ci.png` | Per-country reproduction rate with 95% CI band |
| `excess_deaths_with_ci.png` | Per-country Economist daily excess + CI |
| `manufacturer_share.png` | Per-country stacked manufacturer share over time |
| `testing_volume.png` | Per-country 7-day smoothed tests per thousand |
| `kpi_radar.png` | Per-country polar chart — six engineered indexes |
| `kpi_comparison.png` | Grouped bar across the three countries on six KPIs + overall resilience |

**Country profiles emerging from the plots:**

- **United States** — large absolute counts, strong winter 2020-21 + Omicron waves; vaccination plateaued around 70% fully-vaxxed; manufacturer mix dominated by Pfizer + Moderna; high testing volume; mid-range overall resilience.
- **India** — Delta wave (mid-2021) was catastrophic; vaccination scale-up post-Delta was the fastest absolute campaign in history (Covishield + Covaxin); excess mortality is far higher than reported deaths (under-reporting signal); lower overall resilience driven by mortality burden.
- **Germany** — multiple steady waves rather than one big peak; vaccination 75-80% fully-vax with substantial booster uptake; Pfizer-dominant with smaller AZ/Moderna/J&J slices; high testing intensity; high overall resilience.

---

## 7a. Phase 6 — Dashboard Replica (all 22 dashboard charts in one notebook)

[06_dashboard_replica_notebook.ipynb](06_dashboard_replica_notebook.ipynb) recreates every Plotly visualization from `src/dashboard_app.py` in a single runnable notebook. Charts are interactive in the notebook and export as PNGs to `output/figures/dashboard/` (when `kaleido` is installed).

The notebook ports the dashboard's IBM Carbon colorblind-safe palette (`IBM_BLUE`, `IBM_PURPLE`, `IBM_MAGENTA`, `IBM_ORANGE`, `IBM_YELLOW`, `IBM_TEAL`), continent color map, KPI labels, and the `apply_plot_style()` / `hex_rgba()` helpers, so every chart matches the deployed dashboard 1:1.

### 7a.1 The 22 charts (grouped by dashboard tab)

| # | Tab | Chart | Plotly type |
|---|---|---|---|
| 1 | Overview | Weekly median cases per million by continent | line |
| 2 | Overview | Animated monthly choropleth (peak cases / 1M) | choropleth + animation |
| 3 | Pandemic Waves | Variant wave timeline with named-period vrects | scatter + vrect |
| 4 | Pandemic Waves | Testing intensity vs positivity (bubble = cases) | scatter |
| 5 | Pandemic Waves | Excess vs reported mortality scatter | scatter |
| 6 | Healthcare | Hospital occupancy heatmap (top 14 countries × week) | imshow |
| 7 | Healthcare | Vaccination protection vs mortality burden (bubble = pop) | scatter |
| 8 | Healthcare | Continent KPI comparison (grouped horizontal bar) | bar |
| 9 | Vaccinations | Top-N resilience ranking | bar |
| 10 | Vaccinations | Vaccine willingness by country (Blues colorscale) | bar |
| 11 | Vaccinations | US states extremes (top 10 + bottom 10) | bar |
| 12 | Vaccinations | Manufacturer mix area chart per country (top 6 vaccines) | area |
| 13 | Country Deep Dive | Country trends — cases / deaths / vax overlay | scatter |
| 14 | Country Deep Dive | Country KPI radar vs world average | scatterpolar |
| 15 | Country Deep Dive | Stringency vs R two-row subplot with policy bands | make_subplots |
| 16 | Compare | Country battle (head-to-head KPI bars) | grouped bar |
| 17 | Compare | Pandemic leaderboard with gold/silver/bronze top three | bar |
| 18 | Explore | Vaccination race (animated bar with month slider) | animated bar |
| 19 | Explore | Policy effectiveness — R drop after stringency ≥ 60 | bar |
| 20 | Explore | Correlation explorer with Pearson r annotation | scatter |
| 21 | Explore | Resilience atlas — diverging-color choropleth | choropleth |
| 22 | Explore | COVID arrival map — first ≥1 case per million | choropleth |

### 7a.2 Editable parameters

The notebook exposes single-variable controls at the top of relevant cells so you can swap parameters without diving into chart code:

| Variable | Used by | Default |
|---|---|---|
| `SELECTED_COUNTRY` | charts 12-15 | `'United States'` |
| `BATTLE_C1`, `BATTLE_C2` | chart 16 | `'United States'`, `'India'` |
| `LEADERBOARD_METRIC` / `_LABEL` / `_N` | chart 17 | `'overall_resilience_index'`, 15 |
| `RACE_N` | chart 18 | 15 |
| `EFF_N` | chart 19 | 20 |
| `EXPLORER_X_COL` / `_Y_COL` (+ labels) | chart 20 | fully-vax vs deaths/M |
| `TOP_N` | chart 9 | 20 |

### 7a.3 What each chart adds beyond Phases 3-4

Phase 3 produces 11 storytelling figures and Phase 4 produces 9 per-country figures, both in static matplotlib. Phase 6 is different on three axes:

- **Plotly, not matplotlib** — interactive hover, zoom, animation. The vaccination race (chart 18) and animated world spread (chart 2) only make sense interactively.
- **Faithful dashboard 1:1 reproduction** — same palette, same logic, same composition. If you've used the dashboard, every chart is recognizable.
- **All in one place** — anyone reading the project can run `06_dashboard_replica_notebook.ipynb` end-to-end without launching Streamlit.

### 7a.4 Output figures

When `kaleido` is installed (`pip install kaleido`), 22 PNGs land in `output/figures/dashboard/` named `01_global_waves.png` through `22_covid_arrival_map.png`. Without `kaleido`, charts still render interactively in the notebook; the PNG export silently no-ops.

---

## 7. Phase 5 — KPI Calculation

### 7.1 Country snapshot construction

KPIs are country-level scalars, computed from the **latest non-null observation per country per metric**. This rule (rather than a fixed cutoff date) keeps the most recent reading even if the metric isn't reported on the file's last date. Six source tables are joined: compact, testing, hospital, excess_mortality_economist, yougov_composite (plus the static demographic columns).

### 7.2 Min-max normalization

Every KPI is a weighted average of normalized inputs. Without normalization, a column in [0, 1000] would crush one in [0, 1] inside any weighted sum.

$$\text{MinMax}(x_i) = 100 \cdot \frac{x_i - \min(x)}{\max(x) - \min(x)}$$

Edge cases: all-NaN → NaN; constant column → 50 for everyone (uninformative).

### 7.3 The six dimension KPIs

| KPI | Formula | Direction |
|---|---|---|
| `transmission_risk_index` | 0.5·MM(cases/M) + 0.3·MM(R) + 0.2·MM(positivity) | higher = worse |
| `health_system_stress_index` | 0.45·MM(hosp/M) + 0.35·MM(ICU/M) + 0.20·MM(deaths/M) | higher = worse |
| `vaccination_protection_index` | 0.4·MM(vax) + 0.4·MM(fully) + 0.2·MM(boosters) | higher = better |
| `response_strength_index` | 0.6·MM(stringency) + 0.4·MM(testing/k) | higher = better |
| `mortality_burden_index` | 0.6·MM(reported deaths/M) + 0.4·MM(excess/100k) | higher = worse |
| `vaccine_acceptance_index` | 0.6·MM(willingness) + 0.4·(100 − MM(unwillingness)) | higher = better |

**Weight rationale (summarized):**
- *Transmission*: cases is the most directly observable signal (50%), R is forward-looking but modeled (30%), positivity is a check on the case signal (20%).
- *Health stress*: hospital occupancy is the broadest measure (45%), ICU is the most acute (35%), death-pressure is a downstream pressure indicator (20%).
- *Vaccination protection*: equal weight on first-dose vs full-series (40% each), smaller weight on boosters (20%) because uptake is more variable and many countries reasonably stopped boosting at lower coverage.
- *Response strength*: stringency is the policy lever (60%), testing is partly fiscal capacity (40%).
- *Mortality burden*: reported has near-universal coverage (60%), excess mortality is more variable in coverage (40%).
- *Vaccine acceptance*: willingness is direct (60%), inverted unwillingness adds the negative-direction signal (40%).

### 7.4 Fallback rules (applied in order)

For each component KPI with a missing input, we fall back to a simpler version rather than dropping the country:

1. `health_system_stress_index` missing hospital data → use `MM(deaths/M)` only
2. `response_strength_index` missing testing → use `MM(stringency)` only
3. `mortality_burden_index` missing excess → use `MM(reported deaths/M)` only
4. `vaccine_acceptance_index` missing YouGov → use `vaccination_protection_index` (actual coverage as proxy for acceptance)
5. After the input-level fallbacks, any remaining NaN is filled with the column median — sparse-data countries get the 'typical' score rather than dropping out.

### 7.5 Overall Resilience Index

$$\text{Resilience} = 0.35 \cdot \text{VP} + 0.20 \cdot \text{RS} + 0.15 \cdot \text{VA} - 0.15 \cdot \text{TR} - 0.15 \cdot \text{HSS}$$

Positive contributors total 70%; negative contributors total −30%. Theoretical bounds: **[−30, 70]**. Mortality burden is *not* in this composite — it would double-count what `transmission_risk_index` and `health_system_stress_index` already capture. It's reported alongside as a separate diagnostic.

### 7.6 Top results

**Highest overall resilience:** China, Chile, United Arab Emirates, Qatar, Bhutan
**Lowest overall resilience:** Cameroon, Gabon, Burundi, Madagascar, Yemen
**Highest mortality burden:** Bulgaria, Peru, North Macedonia, Bosnia and Herzegovina, Croatia
**Strongest vaccination protection:** Gibraltar, Chile, Nauru, Cook Islands, Brunei
**Weakest vaccine acceptance signal:** Burundi, Yemen, Papua New Guinea, Madagascar, Congo

These rankings are driven by the latest available values in the local datasets and should be interpreted as analytical summaries, not policy judgments.

---

## 8. Data Quality and Limitations

### 8.1 Phase-1 (cleaning) caveats

- OWID_* aggregates would double-count without the filter — applied to compact, excess_mortality, vaccinations_global.
- Forward-fill of cumulative metrics is correct for monotonic columns (cases, deaths, doses) but would be wrong for rates or policy indicators — only applied to the former.
- Hospital and age-stratified vaccination data are sparse outside Europe / North America.
- Vaccine-policy columns in `oxcgrt_policy` are 100% null for 2020 — those policies didn't exist yet. This is structural, not bad data.

### 8.2 Phase-2 (EDA) caveats

- IQR outlier counts are very high (5-20%) on count columns — but these are wave peaks, not data-quality outliers. Don't filter them out.
- Many columns in `vaccinations_global` are redundant (raw vs interpolated vs rolling) — pick one family for modeling.
- Pearson correlation without lag understates relationships between policy and transmission (which are inherently lagged).

### 8.3 Phase-3/4 (plots) caveats

- 'Latest' country snapshots conflate events from different points in the pandemic timeline.
- The 30-country stringency heatmap shows persistently strict countries — countries that never went strict don't appear at all.
- Country dashboard plots default to US / India / Germany; for other countries, edit the `COUNTRIES = [...]` variable. Country names must match the canonical strings (e.g. 'United States', not 'USA').

### 8.4 Phase-5 (KPI) caveats

- Min-max is **sample-relative** — a country's score depends on the global min/max, so adding/removing countries shifts every score.
- Snapshot timing varies by metric — a country's vaccination value might be from late 2023 while its testing value is from 2022. Both are 'latest non-null' but not the same calendar moment.
- The median fallback dampens signal for sparse-data countries — check `kpi_non_null_count` before drawing strong conclusions about a single country.
- Weights are analytical choices, not empirical truths. Reasonable people would weight differently. Components are reported alongside the composite so anyone can re-aggregate.

---

## 9. Outputs Inventory

### 9.1 Notebooks (`output/`)

- [eda.ipynb](eda.ipynb) — six-phase index
- [01_data_cleaning.ipynb](01_data_cleaning.ipynb) — Phase 1
- [eda_all_datasets.ipynb](eda_all_datasets.ipynb) — Phase 2
- [03_presentation_plots.ipynb](03_presentation_plots.ipynb) — Phase 3
- [04_country_dashboard_plots.ipynb](04_country_dashboard_plots.ipynb) — Phase 4
- [05_kpi_calculation.ipynb](05_kpi_calculation.ipynb) — Phase 5
- [06_dashboard_replica_notebook.ipynb](06_dashboard_replica_notebook.ipynb) — Phase 6

### 9.2 Cleaned data (`output/eda/cleaned/`)

14 files: `compact_clean.csv`, `covax_clean.csv`, `excess_mortality_clean.csv`, `excess_mortality_economist_clean.csv`, `google_mobility_clean.csv`, `hospital_clean.csv`, `oxcgrt_policy_clean.csv`, `testing_clean.csv`, `tracking_r_clean.csv`, `vaccinations_age_clean.csv`, `vaccinations_global_clean.csv`, `vaccinations_manufacturer_clean.csv`, `vaccinations_us_clean.csv`, `yougov_composite_clean.csv`

### 9.3 Per-dataset EDA figures (`output/eda/<dataset>/`)

For each of the 14 datasets: `histograms.png`, `boxplots.png`, `correlation.png`, `pairplot.png`, plus dataset-specific PNGs (e.g. `trend_global.png`, `manufacturer_share.png`, `excess_with_ci.png`).

### 9.4 Presentation figures (`output/figures/`)

11 storytelling figures from Phase 3 (story-named, no number collisions with the project's existing 01_*–11_*.png).

### 9.5 Country figures (`output/figures/countries/`)

9 figures for US/India/Germany from Phase 4.

### 9.5b Dashboard replica figures (`output/figures/dashboard/`)

22 PNGs from Phase 6 (when `kaleido` is installed): `01_global_waves.png`, `02_world_spread.png`, `03_variant_waves.png`, `04_testing_vs_positivity.png`, `05_excess_vs_reported.png`, `06_hospital_heatmap.png`, `07_kpi_scatter.png`, `08_continent_kpi_comparison.png`, `09_resilience_rank.png`, `10_vax_acceptance.png`, `11_us_states.png`, `12_manufacturer_mix.png`, `13_country_trends.png`, `14_country_radar.png`, `15_policy_r_timeline.png`, `16_country_battle.png`, `17_leaderboard.png`, `18_vaccination_race.png`, `19_policy_effectiveness.png`, `20_correlation_explorer.png`, `21_resilience_atlas.png`, `22_covid_arrival_map.png`.

### 9.6 KPI tables (`output/data/`)

- `country_kpi_indexes.csv` — produced by `src/covid_viz_project.py` (the canonical KPI table)
- `kpi_walkthrough.csv` — produced by Phase 5; same KPIs plus all intermediate `mm_*` columns for auditing
- `data_quality_summary.csv` — missingness + dtype audit

---

## 10. How to Reproduce

### 10.1 Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy matplotlib seaborn plotly streamlit python-pptx
```

### 10.2 Run order

1. *(Optional)* Regenerate the canonical KPI table:
   ```bash
   python3 src/covid_viz_project.py
   ```
2. Open notebooks in order in JupyterLab / VS Code. For each: Kernel → Restart & Run All.
   1. `output/01_data_cleaning.ipynb` — produces 14 cleaned CSVs
   2. `output/eda_all_datasets.ipynb` — produces per-dataset EDA figures + interpretation
   3. `output/03_presentation_plots.ipynb` — produces 11 storytelling figures
   4. `output/04_country_dashboard_plots.ipynb` — produces 9 per-country figures
   5. `output/05_kpi_calculation.ipynb` — produces KPI walkthrough and sanity check
   6. `output/06_dashboard_replica_notebook.ipynb` — produces all 22 dashboard charts as interactive Plotly figures (install `kaleido` first if you want PNG export)

Each notebook is self-contained — re-run individual sections without restarting if you're iterating on a single dataset, plot, or KPI.

### 10.3 Interactive dashboard

```bash
streamlit run src/dashboard_app.py
```

Tabs: Overview, Pandemic Waves, Healthcare and Mortality, Vaccinations, Country Deep Dive, Compare, Explore.

---

## Appendix A — Dataset Glossary

### compact.csv (61 cols)
Country-date integrated panel. Headline columns: `total_cases`, `new_cases_smoothed`, `total_deaths`, `new_deaths_smoothed`, all per-million variants, `stringency_index`, `reproduction_rate`, `positive_rate`, `total_tests`, vaccination columns (`people_vaccinated`, `people_fully_vaccinated`, `total_boosters`, all per-hundred variants), demographics (`continent`, `population`, `gdp_per_capita`, `median_age`, etc.).

### oxcgrt_policy.csv (30 cols)
Government response indicators on 0-4 or 0-100 scales. Containment closures (`c1m`-`c8ev`), economic support (`e1`-`e4`), health system (`h1`-`h7`), vaccination policy (`v2*`), composite indexes (`stringency_index`, `containment_health_index`, `stringency_index_weighted_average`).

### vaccinations_manufacturer.csv (4 cols)
Long format: `country`, `vaccine`, `date`, `total_vaccinations`. Top manufacturers: Pfizer/BioNTech, Oxford/AstraZeneca, Moderna, Sinovac, Sinopharm/Beijing, J&J, Sputnik V, Novavax, Covaxin.

### excess_mortality_economist.csv (14 cols)
Economist daily excess-deaths model. Point estimate + 95% CI for both daily and cumulative measures, in absolute and per-100k units.

### excess_mortality.csv (42 cols)
OWID age-stratified excess mortality. Age bands: 0-14, 15-64, 65-74, 75-84, 85+. Both observed and projected deaths plus per-million variants.

### vaccinations_global.csv (29 cols)
Country-level vaccination time series with raw, interpolated, and rolling 6/9/12-month variants of every dose metric. Per-hundred and per-million normalizations.

### vaccinations_us.csv (16 cols)
US state-date vaccination data including share-of-doses-used (administered ÷ distributed).

### vaccinations_age.csv (6 cols)
Country-age-date panel: `people_vaccinated_per_hundred`, `people_fully_vaccinated_per_hundred`, `people_with_booster_per_hundred` per age band per country per date.

### testing.csv (8 cols)
Cumulative + daily tests, both absolute and per-thousand, plus 7-day smoothed variants.

### hospital.csv (11 cols)
Daily ICU / hospital occupancy and weekly admissions, absolute and per-million.

### tracking_r.csv (8 cols)
Modeled reproduction rate `r` with 65% and 95% CIs plus the `days_infectious` model parameter.

### google_mobility.csv (4 cols)
Long format: `country`, `date`, `place`, `trend`. Place categories: retail/recreation, grocery/pharmacy, parks, transit_stations, workplaces, residential. `trend` = % change vs Jan 2020 baseline.

### covax.csv (14 cols)
Country-year COVAX delivery / donation / announcement totals, plus per-capita / per-GDP / per-dose-used normalizations.

### yougov_composite.csv (6 cols)
Vaccine sentiment composite: `willingness_*`, `unwillingness_*`, `uncertain_*` percentages of population willing/unwilling/uncertain about COVID vaccination 'this week', plus current vaccination coverage as reference.

---

## Appendix B — All KPI Formulas in One Place

### Min-max
$$\text{MM}(x_i) = 100 \cdot \frac{x_i - \min(x)}{\max(x) - \min(x)}$$

### Component KPIs
$$\text{TR} = 0.5 \cdot \text{MM(cases/M)} + 0.3 \cdot \text{MM(R)} + 0.2 \cdot \text{MM(positivity)}$$
$$\text{HSS} = 0.45 \cdot \text{MM(hosp/M)} + 0.35 \cdot \text{MM(ICU/M)} + 0.20 \cdot \text{MM(deaths/M)}$$
$$\text{VP} = 0.4 \cdot \text{MM(vax)} + 0.4 \cdot \text{MM(fully)} + 0.2 \cdot \text{MM(boosters)}$$
$$\text{RS} = 0.6 \cdot \text{MM(stringency)} + 0.4 \cdot \text{MM(tests/k)}$$
$$\text{MB} = 0.6 \cdot \text{MM(reported deaths/M)} + 0.4 \cdot \text{MM(excess/100k)}$$
$$\text{VA} = 0.6 \cdot \text{MM(willing)} + 0.4 \cdot (100 - \text{MM(unwilling)})$$

### Overall resilience
$$\text{Resilience} = 0.35 \cdot \text{VP} + 0.20 \cdot \text{RS} + 0.15 \cdot \text{VA} - 0.15 \cdot \text{TR} - 0.15 \cdot \text{HSS}$$

Theoretical bounds: **[−30, 70]**.

---

## Appendix C — Suggested Next Steps

The current pipeline is descriptive. For the modeling phase:

- **Panel regression** of mortality (or excess mortality) on vaccination coverage, policy stringency, and reproduction rate, with country fixed effects.
- **Clustering** on the country-level KPI vector to identify pandemic-response archetypes (e.g. "high-vax / low-stringency" vs "high-stringency / low-vax").
- **Cross-correlation lag analysis** between (stringency, R) and (mobility, cases) — Pearson correlation without lag understates these relationships.
- **Uncertainty propagation** when using Economist excess-mortality — propagate CI bounds rather than using point estimates alone.
- **Sensitivity analysis on KPI weights** — swap the 0.35 / 0.20 / 0.15 / −0.15 / −0.15 mix for alternative weightings and check ranking stability.

---

*Generated by the COVID Insight pipeline. For questions, see the per-phase notebooks linked in §2.*
