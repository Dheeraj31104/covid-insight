# COVID Insight — Illustrated Project Report

A picture-first walkthrough of every step taken in the project, every chart produced, and the data-visualization technique behind each chart. Companion to [final_report.md](final_report.md) (text-heavy reference) — this report is the show-and-tell version.

---

## Table of contents

1. [Executive summary](#1-executive-summary)
2. [Pipeline overview](#2-pipeline-overview)
3. [Data-visualization techniques used](#3-data-visualization-techniques-used)
4. [Phase 1 — Data cleaning](#4-phase-1--data-cleaning)
5. [Phase 2 — Exploratory data analysis](#5-phase-2--exploratory-data-analysis)
6. [Phase 3 — Presentation plots (11 figures)](#6-phase-3--presentation-plots-11-figures)
7. [Phase 4 — Per-country dashboard plots (9 figures)](#7-phase-4--per-country-dashboard-plots-9-figures)
8. [Phase 5 — KPI calculation](#8-phase-5--kpi-calculation)
9. [Phase 6 — Dashboard replica (22 figures)](#9-phase-6--dashboard-replica-22-figures)
10. [Key findings](#10-key-findings)
11. [Limitations](#11-limitations)
12. [How to reproduce](#12-how-to-reproduce)

---

## 1. Executive summary

The project ingests **14 raw COVID-19 datasets**, cleans them into a deterministic 6-phase pipeline, engineers **6 dimension-specific KPIs plus 1 overall resilience score**, and produces **42+ static figures** plus a **22-chart interactive Plotly dashboard**.

| Number | What |
|---:|---|
| 14 | Raw CSVs (cases, deaths, vaccination, policy, hospital, mobility, mortality audit, sentiment) |
| 237 | Countries covered |
| 565,377 | Country-date rows in the integrated panel (`compact`) |
| 6 | Engineered KPIs on a 0–100 scale |
| 1 | Composite overall resilience index |
| 42+ | Static figures across Phases 3, 4, 5 |
| 22 | Interactive Plotly figures in the dashboard replica (Phase 6) |

**Top 5 most resilient countries:** China, Chile, United Arab Emirates, Qatar, Bhutan
**Top 5 highest mortality burden:** Bulgaria, Peru, North Macedonia, Bosnia and Herzegovina, Croatia

Below is the deployed Streamlit dashboard the project culminates in:

![Dashboard preview](screenshots/dashboard_preview.png)

---

## 2. Pipeline overview

```
[14 raw CSVs in project root]
            ↓
Phase 1 — 01_data_cleaning.ipynb
            ↓  output/eda/cleaned/*_clean.csv  (14 files)
Phase 2 — 02_eda_all_datasets.ipynb
            ↓  output/eda/<dataset>/*.png  (per-dataset histograms, boxplots, correlations, pairplots)
Phase 3 — 03_presentation_plots.ipynb
            ↓  output/figures/01–11.png  (11 storytelling figures)
Phase 4 — 04_country_dashboard_plots.ipynb
            ↓  output/figures/countries/*.png  (9 per-country figures)
Phase 5 — 05_kpi_calculation.ipynb
            ↓  output/data/country_kpi_indexes.csv + kpi_walkthrough.csv
Phase 6 — 06_dashboard_replica_notebook.ipynb
            ↓  output/figures/dashboard_light/01–22.png  (22 interactive Plotly figures)
```

Each phase consumes the previous phase's output. The Streamlit app at `src/dashboard_app.py` is the same set of charts as Phase 6, served interactively in the browser.

---

## 3. Data-visualization techniques used

The project deliberately mixes static (matplotlib / seaborn) and interactive (Plotly) techniques. Each technique is chosen to match the question being asked.

| Technique | Used for | Why this technique |
|---|---|---|
| **Multi-series line chart** | Continent wave timelines, country trends | Shows multiple time series on a shared axis — direct comparison of timing and amplitude |
| **Twin-axis (dual-y) line chart** | Stringency vs R, cases vs deaths | Lets two metrics on different scales share a single x-axis without distorting either |
| **Stacked area chart** | Manufacturer vaccine mix over time | Composition + magnitude in one chart; shows both each segment's share and the running total |
| **Histogram with log-y** | Univariate distributions of cases, deaths, doses | Heavy-tailed counts compress unreadable on linear y; log-y reveals the long tail |
| **Boxplot** | Outlier audit per dataset | Five-number summary at a glance; IQR fences expose extreme values |
| **Pearson correlation heatmap** | Cross-feature relationships per dataset | Color-encoded matrix scales to many variables in one image |
| **Pairplot / scatter matrix** | Quick bivariate scan | Combines histograms (diagonal) with scatterplots (off-diagonal) |
| **Bubble scatter (size encoding)** | Vaccination vs deaths, testing vs positivity | Adds a third dimension (population, case count) without adding a panel |
| **Static choropleth** | Resilience atlas, COVID arrival map | Geography is the natural index for country-level scalars |
| **Animated choropleth** | Monthly world spread | Time becomes a slider, geography stays the visual frame |
| **Heatmap (matrix)** | Hospital occupancy by country × week | Dense small-multiples; pattern in time and rank in one chart |
| **Sorted horizontal bar** | Top-N rankings (resilience, willingness, US states) | Long category labels read better horizontally; sorting encodes rank |
| **Grouped horizontal bar** | Continent × KPI comparison, country battle | Compares two grouped dimensions side by side |
| **Polar (radar) chart** | Country KPI profile vs world average | Six KPIs at once, immediate visual fingerprint of strengths and weaknesses |
| **Multi-row subplots (shared x)** | Stringency vs R + policy intensity bands | Multiple aligned panels reveal what changes together over time |
| **Animated bar chart with slider** | Vaccination race | Encodes change over time as motion; rank changes are visceral |
| **Annotated vrect (background bands)** | Pandemic wave timeline | Highlights named time periods (Alpha, Delta, Omicron) without overplotting |
| **Reference line / threshold** | R = 1 line, y = x diagonal in mortality scatter | Anchors the reader to a meaningful value |
| **Diverging colorscale** | Resilience atlas (orange → neutral → blue) | Maps "low / mid / high" to perceptually opposite hues |
| **Categorical color (IBM Carbon)** | Continent encoding everywhere | Colorblind-safe palette; same continent = same color across the project |
| **Custom hover / tooltips** | All Plotly charts | Detail-on-demand without crowding the chart |

The dashboard (Phase 6) and replica notebook use the **IBM Carbon colorblind-safe palette** (`#648fff`, `#785ef0`, `#dc267f`, `#fe6100`, `#ffb000`, `#009d9a`) and a shared `apply_plot_style()` helper so every chart has a consistent dark theme.

---

## 4. Phase 1 — Data cleaning

### Steps applied to each dataset

1. **Date parsing** — `pd.to_datetime(..., errors='coerce')` on every `date` / `time` column
2. **Duplicate removal** — exact duplicate rows dropped
3. **OWID aggregate filter** — rows starting with `OWID_` (continents, income groups, World total) removed where applicable, so they don't double-count when grouping by country
4. **Type coercion** — policy indicators forced to numeric; `year` cast to integer in COVAX
5. **Categorical casting** — `age_group`, `vaccine` cast to ordered categories
6. **Fully-null column drop** — e.g. `human_development_index` (100% NaN) dropped
7. **Forward-fill of cumulative metrics** — within country only, on monotonic columns (`total_cases`, `total_deaths`, `total_vaccinations`)
8. **Save** — cleaned dataframe written to `output/eda/cleaned/<name>_clean.csv`

Result: 14 cleaned CSVs that downstream phases consume. A `data_quality_summary.csv` audit ships in `output/data/`.

### Phase 1 observations

- Hospital, ICU, age-stratified vaccination, and excess-mortality reporting concentrate in Europe + a few Americas. Cross-country comparisons on these metrics are biased toward high-income outcomes.
- Without the OWID_* filter, a single row could be counted as 'Germany' AND 'OWID_EUR' AND 'OWID_HIC' AND 'OWID_WRL'.
- Policy indicators in OXCGRT are bimodal at endpoints — governments tended to be at 0 or max stringency, rarely in the middle.

---

## 5. Phase 2 — Exploratory data analysis

For each of the 14 cleaned datasets the same five-step EDA template is applied:

1. **Load + inspect** — shape, dtypes, memory
2. **Univariate** — histograms (log-y where skewed) + boxplots + IQR-based outlier table
3. **Bivariate** — Pearson correlation heatmap + seaborn pairplot on top numerics (sampled to 5,000 rows where needed)
4. **Dataset-specific plot** — time series, top-entity bar, age-stratified boxplot, manufacturer share, etc.
5. **Memory release** — `del df; gc.collect()` so all 14 datasets fit in one kernel session

### Representative EDA outputs (from `output/eda/compact/`)

**Distributions (histograms, log-y where heavy-tailed):**

![Compact histograms](eda/compact/histograms.png)

*Technique: histogram grid. Shows the right-skew that motivates per-capita normalization for cross-country comparisons.*

**Correlation heatmap:**

![Compact correlation heatmap](eda/compact/correlation.png)

*Technique: Pearson correlation heatmap with diverging colorscale. Cases / deaths / vaccination clusters are immediately visible; mobility variables form their own block.*

**Continent-level deaths boxplot:**

![Deaths by continent](eda/compact/deaths_by_continent.png)

*Technique: grouped boxplot. Five-number summary per continent — Europe and South America carry highest deaths/M medians; Africa lowest (partly under-reporting).*

**Time coverage matrix:**

![Time coverage](eda/compact/time_coverage.png)

*Technique: country × month presence matrix. Shows when each country starts reporting; reveals reporting gaps that downstream phases must respect.*

**Excess-mortality with confidence interval (from `output/eda/excess_mortality_economist/`):**

![Excess mortality with CI](eda/excess_mortality_economist/excess_with_ci.png)

*Technique: line chart with shaded CI band. The narrowness of the band itself encodes data quality — narrow for US/UK, wide for sub-Saharan Africa.*

### Cross-dataset patterns from EDA

- Heavy right skew on every count column → log transforms required for sensible histograms
- Per-capita normalization tightens distributions considerably → preferred for cross-country work
- Reproduction rate distributions concentrate near 1.0 — the epidemiological attractor is visible across every country
- Waves are synchronized at the continent scale but country-level timing varies by weeks
- Excess mortality tracks reported COVID deaths closely in high-reporting countries and diverges massively in low-reporting countries — the gap *is* the data-quality signal

Every per-dataset folder under `output/eda/<dataset>/` follows the same pattern (`histograms.png`, `boxplots.png`, `correlation.png`, `pairplot.png`, plus dataset-specific PNGs).

---

## 6. Phase 3 — Presentation plots (11 figures)

Eleven publication-quality cross-dataset figures saved to `output/figures/`. These are the slide-deck-ready versions: clean labels, story-driven, one insight per chart.

### 6.1 Global wave timeline

![Wave timeline global](figures/wave_timeline_global.png)

**Technique:** twin-axis line chart with annotated variant periods.
**What it shows:** Global daily new cases + deaths on independent y-scales over the entire pandemic, with Alpha / Delta / Omicron labels positioned at their respective peaks.
**Takeaway:** The macro-shape of the pandemic in one chart — three named waves with clearly different case-to-death ratios.

### 6.2 Continent case waves

![Continent case waves](figures/continent_case_waves.png)

**Technique:** multi-series line chart (one line per continent), weekly aggregation.
**What it shows:** Which continent led each wave and when they peaked. North America + Europe lead the early waves; Asia leads the early Omicron wave.
**Takeaway:** The pandemic was synchronized at the continent scale but not simultaneous — wave timing differed by weeks.

### 6.3 Stringency heatmap

![Stringency heatmap](figures/stringency_heatmap.png)

**Technique:** heatmap matrix (country × month, color = stringency 0-100), top 30 most-persistent-strict countries.
**What it shows:** When each country imposed strict policies and for how long. The matrix reveals "strict-and-released" vs "sustained-stringency" national strategies.
**Takeaway:** Policy stringency was a country-personality variable, not just a wave-response variable.

### 6.4 Vaccination vs deaths

![Vaccination vs deaths](figures/vax_vs_deaths_scatter.png)

**Technique:** bubble scatter (size = population, color = continent), per-country snapshot, extreme countries labeled.
**What it shows:** Higher vaccination coverage tends to associate with lower long-run deaths/M, but the spread is wide because pre-vaccination wave burden confounds the outcome.
**Takeaway:** Vaccination is the strongest single predictor of post-2021 mortality, but it doesn't undo prior wave damage.

### 6.5 Testing intensity vs positivity

![Testing vs positivity](figures/testing_vs_positivity.png)

**Technique:** log-x bubble scatter (size = case count).
**What it shows:** A surveillance-quality lens. Bottom-right is the sweet spot: high testing volume + low positivity = good detection. Top-left = under-testing relative to active transmission.
**Takeaway:** Surveillance quality varies by orders of magnitude across countries.

### 6.6 Hospital stress top 15

![Hospital stress top 15](figures/hospital_stress_top15.png)

**Technique:** sorted horizontal bar of peak ICU occupancy per million.
**What it shows:** Which countries hit the highest hospital pressure peaks. Small-population European states dominate the ranking because per-million normalization on small denominators amplifies sharp peaks.
**Takeaway:** Per-capita normalization is necessary for fair comparison but rewards small countries; both raw and per-capita rankings are useful for different questions.

### 6.7 Excess vs reported mortality

![Excess vs reported](figures/excess_vs_reported_scatter.png)

**Technique:** scatter with y = x reference diagonal, country labels.
**What it shows:** Distance above the diagonal = under-reporting. Eastern European countries cluster well above the line.
**Takeaway:** Reported COVID deaths systematically underestimate true mortality in countries with weaker civil-registration systems.

### 6.8 Vaccine acceptance vs coverage

![Acceptance vs coverage](figures/acceptance_vs_coverage.png)

**Technique:** scatter (stated willingness vs actual fully-vaccinated coverage), country labels.
**What it shows:** Stated willingness from YouGov surveys plotted against actual coverage. Japan sits low on stated willingness despite high actual coverage — the canonical exception.
**Takeaway:** Stated willingness ≠ actual uptake; supply, policy, and access matter as much as sentiment.

### 6.9 US state vaccination ranking

![US state vaccination ranking](figures/us_state_vax_ranking.png)

**Technique:** dual-color sorted horizontal bar — top 10 + bottom 10 in one panel.
**What it shows:** ~30-point spread between leading and lagging states; geography mirrors political geography.
**Takeaway:** State-level outcome variation is large enough that "the United States" is a poor unit of analysis.

### 6.10 Vaccine manufacturer share over time

![Manufacturer share over time](figures/manufacturer_share_over_time.png)

**Technique:** stacked area chart (composition + magnitude over time).
**What it shows:** Pfizer/AstraZeneca dominate early, Sinovac rises mid-2021, Moderna and J&J join in late 2021, Novavax appears in 2022.
**Takeaway:** Vaccine mix tracks geopolitical blocs more than efficacy data.

### 6.11 Resilience top 20

![Resilience top 20](figures/resilience_top20.png)

**Technique:** sorted horizontal bar with continent color encoding.
**What it shows:** The composite ranking from Phase 5 — China, Chile, UAE, Qatar, Bhutan are top five.
**Takeaway:** High resilience requires *both* response strength and vaccination protection — countries strong in one but not the other don't reach the top.

---

## 7. Phase 4 — Per-country dashboard plots (9 figures)

Recreates per-country dashboard charts from `src/dashboard_app.py` for **United States, India, Germany** as static figures. Country list is a single editable variable (`COUNTRIES = [...]`) at the top of the notebook.

### 7.1 Cases / deaths timeline

![Cases & deaths timeline](figures/countries/cases_deaths_timeline.png)

**Technique:** small multiples (one panel per country), twin-axis line chart per panel.
**What it shows:** Cases and deaths overlaid on independent y-scales. India's Delta wave (mid-2021) is visually overwhelming; the US shows winter-2020 + Omicron peaks; Germany shows multiple smaller waves rather than one dominant peak.

### 7.2 Vaccination progress

![Vaccination progress](figures/countries/vaccination_progress.png)

**Technique:** small-multiples line chart with three series per panel (vax / fully-vax / boosters as % population).
**What it shows:** All three countries reached high partial-vax coverage; full-coverage and booster gaps differ — Germany highest booster uptake, US plateaued around 70% fully-vaxxed.

### 7.3 Stringency vs R

![Stringency vs R](figures/countries/stringency_vs_r.png)

**Technique:** small-multiples twin-axis line chart with R = 1 reference line.
**What it shows:** When stringency rises, R tends to fall through the 1.0 threshold a few weeks later — clearest in India's first lockdown response.

### 7.4 Reproduction rate with CI

![R with CI](figures/countries/r_with_ci.png)

**Technique:** small-multiples line chart with shaded 95% CI band and R = 1 reference line.
**What it shows:** CI width itself encodes data sparsity — wide bands during low-test periods, narrow during high-test periods.

### 7.5 Excess deaths with CI

![Excess deaths with CI](figures/countries/excess_deaths_with_ci.png)

**Technique:** small-multiples line chart with shaded CI band.
**What it shows:** India's CI is wide for parts of 2021 — the model is uncertain about exactly how undercount-heavy the Delta wave was, but its lower bound is still well above reported deaths.

### 7.6 Manufacturer share over time

![Manufacturer share per country](figures/countries/manufacturer_share.png)

**Technique:** small-multiples stacked area chart.
**What it shows:** US is Pfizer + Moderna dominated, India is Covishield + Covaxin, Germany is Pfizer-heavy with smaller AZ / Moderna / J&J slices.

### 7.7 Testing volume

![Testing volume](figures/countries/testing_volume.png)

**Technique:** small-multiples line chart of 7-day smoothed tests per thousand.
**What it shows:** Germany sustains the highest test density of the three; India ramps tests more reactively around major waves.

### 7.8 Country KPI radar

![KPI radar](figures/countries/kpi_radar.png)

**Technique:** radar (polar) chart with one closed polygon per country.
**What it shows:** Each country's six-dimensional fingerprint at a glance — Germany large vaccination/response area, India large mortality-burden vertex, US balanced but mid-range.

### 7.9 KPI comparison bar

![KPI comparison](figures/countries/kpi_comparison.png)

**Technique:** grouped bar chart, KPIs on x, country as the color group.
**What it shows:** Same data as the radar but ranked — easier for "country A vs B on KPI K" reading; harder for whole-profile reading.

---

## 8. Phase 5 — KPI calculation

Phase 5 builds country-level scalars from the latest non-null observation per metric per country, then min-max-normalizes everything onto a 0–100 scale before combining via fixed weights.

### Min-max formula

$$\text{MinMax}(x_i) = 100 \cdot \frac{x_i - \min(x)}{\max(x) - \min(x)}$$

### The six dimension KPIs

| KPI | Formula | Direction |
|---|---|---|
| `transmission_risk_index` | 0.5·MM(cases/M) + 0.3·MM(R) + 0.2·MM(positivity) | higher = worse |
| `health_system_stress_index` | 0.45·MM(hosp/M) + 0.35·MM(ICU/M) + 0.20·MM(deaths/M) | higher = worse |
| `vaccination_protection_index` | 0.4·MM(vax) + 0.4·MM(fully) + 0.2·MM(boosters) | higher = better |
| `response_strength_index` | 0.6·MM(stringency) + 0.4·MM(testing/k) | higher = better |
| `mortality_burden_index` | 0.6·MM(reported deaths/M) + 0.4·MM(excess/100k) | higher = worse |
| `vaccine_acceptance_index` | 0.6·MM(willingness) + 0.4·(100 − MM(unwillingness)) | higher = better |

### Composite

$$\text{Resilience} = 0.35 \cdot \text{VP} + 0.20 \cdot \text{RS} + 0.15 \cdot \text{VA} - 0.15 \cdot \text{TR} - 0.15 \cdot \text{HSS}$$

Theoretical bounds: **[−30, 70]**. Mortality burden is reported alongside but excluded from the composite to avoid double-counting what transmission and health-stress already encode.

### KPI distributions across countries

![KPI distributions](figures/kpi_distributions.png)

**Technique:** multi-panel histograms (one panel per KPI).
**What it shows:** Each KPI's empirical distribution across the 237 countries. Vaccination and acceptance distributions are bimodal; transmission and stress are right-skewed; the response strength index is closer to uniform.
**Takeaway:** No KPI is normally distributed — choosing min-max over z-scores is the right call here.

### Fallback rules

For each component KPI with a missing input, a simpler version replaces it rather than dropping the country:

1. `health_system_stress_index` missing hospital → use deaths/M only
2. `response_strength_index` missing testing → use stringency only
3. `mortality_burden_index` missing excess → use reported deaths/M only
4. `vaccine_acceptance_index` missing YouGov → use vaccination protection (actual coverage as proxy)
5. Any remaining NaN → column median

The full per-country KPI table lives in `output/data/country_kpi_indexes.csv`; the auditable per-step walkthrough lives in `output/data/kpi_walkthrough.csv`.

---

## 9. Phase 6 — Dashboard replica (22 figures)

[06_dashboard_replica_notebook.ipynb](06_dashboard_replica_notebook.ipynb) recreates every Plotly visualization from `src/dashboard_app.py` in one runnable notebook. All charts use the IBM Carbon colorblind-safe palette and a shared dark theme; the file `apply_plot_style()` is the single styling source of truth.

### 9.1 Global wave timeline

![Global waves](figures/dashboard_light/01_global_waves.png)

**Technique:** multi-series line chart (weekly continent medians).
**What it shows:** The dashboard's headline "where waves came from when" view, weekly resolution. North America and South America peak in winter 2020-21; Asia leads the early Omicron wave.

### 9.2 Animated world spread (monthly choropleth)

![World spread](figures/dashboard_light/02_world_spread.png)

**Technique:** animated choropleth map with month frames.
**What it shows:** Static frame from the animation — when run interactively the user scrubs through monthly snapshots and watches the virus colorize across the map. Encodes both geography and time without faceting.

### 9.3 Variant wave timeline

![Variant waves](figures/dashboard_light/03_variant_waves.png)

**Technique:** filled line chart with annotated background bands (vrects) for each variant period.
**What it shows:** Global median cases with Alpha / Delta / Omicron / BA.5 / XBB periods shaded behind. The annotation spans the named period instead of pointing to a specific date.

### 9.4 Testing intensity vs positivity (bubble)

![Testing vs positivity](figures/dashboard_light/04_testing_vs_positivity.png)

**Technique:** bubble scatter, color = continent, size = new cases / 1M.
**What it shows:** Same surveillance quality lens as Phase 3, but with the dashboard's IBM palette and bubble-size encoding for active case load.

### 9.5 Excess vs reported mortality

![Excess vs reported](figures/dashboard_light/05_excess_vs_reported.png)

**Technique:** scatter with y = x diagonal, color by continent.
**What it shows:** Distance above the diagonal = how much under-reporting hides true mortality. Eastern Europe sits highest above; high-income western countries cluster on the diagonal.

### 9.6 Hospital occupancy heatmap

![Hospital heatmap](figures/dashboard_light/06_hospital_heatmap.png)

**Technique:** heatmap matrix (country × week).
**What it shows:** Top 14 countries by recent hospital occupancy plotted across the last 120 days; reveals which countries were under sustained pressure vs spike-and-clear.

### 9.7 Vaccination protection vs mortality burden

![KPI scatter](figures/dashboard_light/07_kpi_scatter.png)

**Technique:** bubble scatter, size = population, color = continent.
**What it shows:** The expected KPI story — countries cluster bottom-right (high vaccination, low mortality) — with notable exceptions on the upper-right (high vaccination but still high mortality, often from large pre-vax wave damage).

### 9.8 Continent KPI comparison

![Continent KPI comparison](figures/dashboard_light/08_continent_kpi_comparison.png)

**Technique:** grouped horizontal bar chart, KPI on y, continent as the color group.
**What it shows:** Each continent's average score on each of the six KPIs. Europe leads on response and vaccination; Africa lowest on mortality burden (under-reporting) but also lowest on vaccination.

### 9.9 Resilience ranking (top 20)

![Resilience rank](figures/dashboard_light/09_resilience_rank.png)

**Technique:** sorted horizontal bar, color = continent.
**What it shows:** The interactive version of Phase 3's resilience top-20. `TOP_N` is editable in the cell.

### 9.10 Vaccine willingness by country

![Vax acceptance](figures/dashboard_light/10_vax_acceptance.png)

**Technique:** sorted horizontal bar, color-graded by value (Blues colorscale).
**What it shows:** The latest YouGov willingness percentage per country, rank-ordered.

### 9.11 US states vaccination extremes

![US states](figures/dashboard_light/11_us_states.png)

**Technique:** two-color sorted horizontal bar (top 10 + bottom 10 jointly).
**What it shows:** State-level coverage spread; Northeast / West Coast lead, Mountain / South lag.

### 9.12 Vaccine manufacturer mix

![Manufacturer mix](figures/dashboard_light/12_manufacturer_mix.png)

**Technique:** stacked area chart, quarterly aggregation, top-6 vaccines.
**What it shows:** For the selected country (default `'United States'`), the cumulative-doses share by manufacturer over time. Editable via `SELECTED_COUNTRY`.

### 9.13 Country trends (cases / deaths / vax overlay)

![Country trends](figures/dashboard_light/13_country_trends.png)

**Technique:** multi-series line chart, three time series (filled cases area + deaths line + dashed vaccination line).
**What it shows:** The selected country's full pandemic story in one panel — when waves hit, when vaccination caught up, when deaths peaked.

### 9.14 Country KPI radar vs world average

![KPI radar](figures/dashboard_light/14_country_radar.png)

**Technique:** radar (Scatterpolar) chart with two closed polygons (country + world average).
**What it shows:** The selected country's six-dimensional fingerprint with a world-average shadow. Spotting strengths and weaknesses takes one glance.

### 9.15 Policy stringency vs R (subplot)

![Policy R timeline](figures/dashboard_light/15_policy_r_timeline.png)

**Technique:** two-row subplot with shared x-axis. Top row: dual-axis line + filled stringency + R = 1 reference line. Bottom row: stacked policy intensity bands (one band per policy, normalized to a 0–1 strip).
**What it shows:** Whether R fell after policies tightened, and which specific policies were active when. The bottom-row band layout makes "which interventions were on at this moment" readable without overplotting.

### 9.16 Country battle (head-to-head)

![Country battle](figures/dashboard_light/16_country_battle.png)

**Technique:** grouped horizontal bar chart, two countries per KPI.
**What it shows:** Direct side-by-side comparison on overall resilience plus all six KPIs. Editable via `BATTLE_C1`, `BATTLE_C2`. Default United States vs India.

### 9.17 Pandemic leaderboard

![Leaderboard](figures/dashboard_light/17_leaderboard.png)

**Technique:** sorted horizontal bar with gold / silver / bronze color encoding for top three.
**What it shows:** Top-N by any chosen metric. Lower-better metrics (transmission, stress, mortality) sort ascending; higher-better metrics sort descending. Editable via `LEADERBOARD_METRIC` / `_LABEL` / `_N`.

### 9.18 Vaccination race (animated)

![Vaccination race](figures/dashboard_light/18_vaccination_race.png)

**Technique:** animated horizontal bar chart with month slider and play/pause buttons.
**What it shows:** Static frame from the animation; when run interactively, country bars reorder over time as countries pass each other in cumulative coverage. Encodes rank dynamics that static rankings can't.

### 9.19 Policy effectiveness

![Policy effectiveness](figures/dashboard_light/19_policy_effectiveness.png)

**Technique:** sorted horizontal bar with diverging color encoding (green = effective, orange = ineffective), threshold reference line at 0.
**What it shows:** For each country, the mean R drop in the 21 days after stringency first hit ≥60, vs the 21 days before. Top-N by R drop. The reference line at zero separates effective from ineffective responses.

### 9.20 Correlation explorer

![Correlation explorer](figures/dashboard_light/20_correlation_explorer.png)

**Technique:** scatter with on-chart annotation showing the Pearson r.
**What it shows:** Any two KPIs the user picks. Default: fully vaccinated vs total deaths/M (negative correlation expected and visible). Pearson r is the headline number; the cloud shape is the qualitative check.

### 9.21 Resilience atlas

![Resilience atlas](figures/dashboard_light/21_resilience_atlas.png)

**Technique:** static choropleth with diverging colorscale (IBM orange → neutral → IBM blue).
**What it shows:** Overall resilience by country. Color is mapped to the 5th–95th percentile range so outliers don't crush the middle.

### 9.22 COVID arrival map

![Arrival map](figures/dashboard_light/22_covid_arrival_map.png)

**Technique:** static choropleth, color = days after first global arrival.
**What it shows:** When COVID-19 first reached ≥1 case per million in each country, measured in days since the global first arrival. China is the dark anchor; small island states are the lightest (latest) arrivals.

---

## 10. Key findings

- **Pandemic outcomes are multi-dimensional.** Cases alone don't tell the story — testing, hospital pressure, policy response, vaccination, excess mortality, and acceptance all matter. The six engineered KPIs make these dimensions comparable on a common 0–100 scale.
- **Vaccination is the strongest single predictor of post-2021 mortality**, but it doesn't undo prior wave damage. High-vaccination / high-mortality countries usually had catastrophic pre-vax waves.
- **Reported COVID deaths systematically under-count in countries with weaker civil-registration systems.** Excess mortality (Economist model) is the audit; the gap above the y = x diagonal is the data-quality signal.
- **Policy effects are real but lagged.** Instantaneous correlation between stringency and R undersells the relationship — the chart-19 R-drop analysis (3 weeks after stringency ≥60) consistently shows declines.
- **Vaccine acceptance ≠ vaccine uptake.** Japan's high coverage despite low stated willingness is the reminder that supply, policy, and access matter as much as sentiment.
- **Top resilience requires balanced strength.** Top 5 (China, Chile, UAE, Qatar, Bhutan) score above-average on both response strength *and* vaccination; countries strong in one dimension only don't reach the top.

---

## 11. Limitations

- **Min-max normalization is sample-relative** — adding or removing countries shifts every score.
- **'Latest non-null per metric' snapshots conflate moments** — a country's vaccination might be from 2023 and its testing from 2022; both are 'latest' but not the same calendar date.
- **Hospital and excess-mortality reporting are sparse outside Europe / North America** — fallbacks reduce but don't eliminate this bias.
- **Pearson correlation without lag understates policy ↔ transmission relationships** — proper analysis requires cross-correlation lag scans.
- **Weights are analytical choices**, not empirical truths. The composite resilience formula (0.35 / 0.20 / 0.15 / −0.15 / −0.15) is documented and component scores are reported alongside so anyone can re-aggregate.
- **The dashboard race / animation charts (Phase 6 charts 2 and 18) only fully convey their story interactively** — the embedded PNGs are single frames.

---

## 12. How to reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy matplotlib seaborn plotly streamlit kaleido
```

Run notebooks in order from `output/`:

1. `01_data_cleaning.ipynb` → 14 cleaned CSVs
2. `02_eda_all_datasets.ipynb` → per-dataset EDA figures
3. `03_presentation_plots.ipynb` → 11 storytelling figures
4. `04_country_dashboard_plots.ipynb` → 9 per-country figures
5. `05_kpi_calculation.ipynb` → KPI walkthrough + sanity check
6. `06_dashboard_replica_notebook.ipynb` → 22 interactive Plotly figures

For the live interactive dashboard:

```bash
streamlit run src/dashboard_app.py
```

Tabs: Overview, Pandemic Waves, Healthcare and Mortality, Vaccinations, Country Deep Dive, Compare, Explore.

---

*Companion to [final_report.md](final_report.md). For the canonical text-only reference, see that file.*
