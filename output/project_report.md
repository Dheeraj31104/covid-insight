# COVID-19 Data Visualization Project

## Project Structure
This project is organized into four phases requested for the course submission:

1. **Data Cleaning**
2. **Exploratory Data Analysis**
3. **KPI Indexes**
4. **Meaningful Insight Plots**

## Phase 1: Data Cleaning
- Standardized all `date` fields into datetime format.
- Restricted the integrated country analysis to real countries and removed aggregate `OWID_*` entities.
- Converted numeric indicators such as cases, deaths, testing, vaccination, mobility, and hospital burden into analysis-ready numeric fields.
- Exported a data quality audit to `output/data/data_quality_summary.csv`.
- The columns with the highest missingness in the integrated table were: human_development_index, icu_patients_per_million, hosp_patients_per_million, total_boosters_per_hundred, people_fully_vaccinated_per_hundred.

## Phase 2: Exploratory Data Analysis
- The pandemic profile differs strongly by continent, particularly in wave timing and peak intensity.
- Policy stringency and the reproduction rate are related, but the relationship is not perfectly linear because policy effects arrive with lags and differ by enforcement quality.
- Testing intensity and positivity rate reveal where low surveillance likely hides transmission.
- Excess mortality helps capture under-reported or indirectly reported pandemic burden.

## Phase 3: KPI Indexes
Constructed six KPI-style indexes on a 0-100 normalized scale:

- `transmission_risk_index`
- `health_system_stress_index`
- `vaccination_protection_index`
- `response_strength_index`
- `mortality_burden_index`
- `vaccine_acceptance_index`

These were combined into an `overall_resilience_index`.

### KPI Highlights
- Highest overall resilience: China, Chile, United Arab Emirates, Qatar, Bhutan
- Lowest overall resilience: Cameroon, Gabon, Burundi, Madagascar, Yemen
- Highest mortality burden: Bulgaria, Peru, North Macedonia, Bosnia and Herzegovina, Croatia
- Strongest vaccination protection: Gibraltar, Chile, Nauru, Cook Islands, Brunei
- Weakest vaccine acceptance signal: Burundi, Yemen, Papua New Guinea, Madagascar, Congo

The full KPI table is saved as `output/data/country_kpi_indexes.csv`.

## Phase 4: Meaningful Insight Plots
Generated 11 plots in `output/figures/`:

1. `01_cases_by_continent.png`: Weekly case intensity comparison by continent.
2. `02_data_missingness.png`: Missing-value audit to justify cleaning choices.
3. `03_stringency_vs_r.png`: Relationship between restrictions and transmission dynamics.
4. `04_vaccination_vs_deaths.png`: Vaccination coverage against long-run death burden.
5. `05_testing_vs_positivity.png`: Testing effort against positivity as a surveillance lens.
6. `06_hospital_heatmap.png`: Hospital occupancy pressure among highest-burden countries.
7. `07_excess_vs_reported.png`: Reported mortality compared with estimated excess mortality.
8. `08_vaccine_acceptance.png`: Public willingness to vaccinate across surveyed countries.
9. `09_us_vaccination_extremes.png`: Highest and lowest vaccination coverage across US states.
10. `10_manufacturer_mix.png`: Vaccine manufacturer mix over time.
11. `11_resilience_index.png`: Composite resilience ranking.

## Suggested Presentation Narrative
- Start with data quality and why cleaning is necessary before analysis.
- Show the global trajectory using continent-level case waves.
- Move into explanatory relationships: policy, testing, vaccination, and mortality.
- Introduce KPI indexes as an original contribution beyond simple descriptive charts.
- End with the resilience ranking and discuss why pandemic outcomes depend on both health response and social acceptance.
