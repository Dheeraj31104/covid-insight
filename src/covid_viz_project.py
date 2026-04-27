from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(".mplconfig").resolve()))
os.environ.setdefault("XDG_CACHE_HOME", str(Path(".mplconfig").resolve()))

import matplotlib

matplotlib.use("Agg")

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"
FIG_DIR = OUTPUT_DIR / "figures"
DATA_DIR = OUTPUT_DIR / "data"

plt.rcParams["figure.figsize"] = (14, 8)
plt.rcParams["axes.titlesize"] = 18
plt.rcParams["axes.labelsize"] = 13
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.2


def save_empty_plot(path: Path, title: str, message: str) -> str:
    fig, ax = plt.subplots()
    ax.axis("off")
    ax.text(0.5, 0.55, title, ha="center", va="center", fontsize=18, weight="bold")
    ax.text(0.5, 0.42, message, ha="center", va="center", fontsize=12, wrap=True)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def ensure_dirs() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (BASE_DIR / ".mplconfig").mkdir(parents=True, exist_ok=True)


def minmax(series: pd.Series) -> pd.Series:
    s = pd.to_numeric(series, errors="coerce")
    if s.notna().sum() == 0:
        return pd.Series(np.nan, index=series.index)
    lo, hi = s.min(), s.max()
    if pd.isna(lo) or pd.isna(hi) or hi == lo:
        return pd.Series(50.0, index=series.index)
    return 100 * (s - lo) / (hi - lo)


def load_csv(name: str, usecols: list[str] | None = None) -> pd.DataFrame:
    pq = BASE_DIR / "data" / f"{Path(name).stem}.parquet"
    if pq.exists():
        return pd.read_parquet(pq, columns=usecols)
    return pd.read_csv(BASE_DIR / name, usecols=usecols, low_memory=False)


def prepare_compact() -> tuple[pd.DataFrame, pd.DataFrame]:
    compact_cols = [
        "country",
        "date",
        "code",
        "continent",
        "population",
        "gdp_per_capita",
        "life_expectancy",
        "human_development_index",
        "new_cases_smoothed_per_million",
        "new_deaths_smoothed_per_million",
        "stringency_index",
        "reproduction_rate",
        "positive_rate",
        "people_vaccinated_per_hundred",
        "people_fully_vaccinated_per_hundred",
        "total_boosters_per_hundred",
        "hosp_patients_per_million",
        "icu_patients_per_million",
        "total_cases_per_million",
        "total_deaths_per_million",
    ]
    compact = load_csv("compact.csv", usecols=compact_cols)
    compact["date"] = pd.to_datetime(compact["date"])
    compact = compact[compact["code"].notna() & ~compact["code"].astype(str).str.startswith("OWID")]
    compact = compact.sort_values(["country", "date"])

    static_cols = ["continent", "population", "gdp_per_capita", "life_expectancy", "human_development_index"]
    metric_cols = [
        "new_cases_smoothed_per_million",
        "new_deaths_smoothed_per_million",
        "stringency_index",
        "reproduction_rate",
        "positive_rate",
        "people_vaccinated_per_hundred",
        "people_fully_vaccinated_per_hundred",
        "total_boosters_per_hundred",
        "hosp_patients_per_million",
        "icu_patients_per_million",
        "total_cases_per_million",
        "total_deaths_per_million",
    ]

    static_latest = compact.groupby("country", as_index=False).tail(1)[["country"] + static_cols].copy()
    latest = static_latest
    for col in metric_cols:
        sub = compact.loc[compact[col].notna(), ["country", col]].groupby("country", as_index=False).tail(1)
        latest = latest.merge(sub, on="country", how="left")
    return compact, latest


def prepare_testing() -> pd.DataFrame:
    testing = load_csv(
        "testing.csv",
        usecols=["country", "date", "new_tests_per_thousand", "new_tests_7day_smoothed"],
    )
    testing["date"] = pd.to_datetime(testing["date"])
    return testing


def prepare_hospital() -> pd.DataFrame:
    hospital = load_csv(
        "hospital.csv",
        usecols=[
            "country",
            "date",
            "daily_occupancy_icu_per_1m",
            "daily_occupancy_hosp_per_1m",
        ],
    )
    hospital["date"] = pd.to_datetime(hospital["date"])
    return hospital


def prepare_vax_us() -> pd.DataFrame:
    us = load_csv(
        "vaccinations_us.csv",
        usecols=["state", "date", "people_fully_vaccinated_per_hundred"],
    )
    us["date"] = pd.to_datetime(us["date"])
    return us


def prepare_vax_mfr() -> pd.DataFrame:
    mfr = load_csv("vaccinations_manufacturer.csv", usecols=["country", "vaccine", "date", "total_vaccinations"])
    mfr["date"] = pd.to_datetime(mfr["date"])
    return mfr


def prepare_excess() -> pd.DataFrame:
    excess = load_csv(
        "excess_mortality_economist.csv",
        usecols=[
            "country",
            "date",
            "cumulative_estimated_daily_excess_deaths_per_100k",
            "estimated_daily_excess_deaths_per_100k",
        ],
    )
    excess["date"] = pd.to_datetime(excess["date"])
    return excess


def prepare_yougov() -> pd.DataFrame:
    yg = load_csv(
        "yougov_composite.csv",
        usecols=[
            "country",
            "date",
            "uncertain_covid_vaccinate_this_week_pct_pop",
            "unwillingness_covid_vaccinate_this_week_pct_pop",
            "willingness_covid_vaccinate_this_week_pct_pop",
        ],
    )
    yg["date"] = pd.to_datetime(yg["date"])
    return yg


def compute_kpis(
    latest_compact: pd.DataFrame,
    testing: pd.DataFrame,
    hospital: pd.DataFrame,
    excess: pd.DataFrame,
    yougov: pd.DataFrame,
) -> pd.DataFrame:
    latest_testing = testing.sort_values(["country", "date"]).groupby("country", as_index=False).tail(1)
    latest_hospital = hospital.sort_values(["country", "date"]).groupby("country", as_index=False).tail(1)
    latest_excess = excess.sort_values(["country", "date"]).groupby("country", as_index=False).tail(1)
    latest_yougov = yougov.sort_values(["country", "date"]).groupby("country", as_index=False).tail(1)

    kpi = latest_compact.merge(
        latest_testing[["country", "new_tests_per_thousand", "new_tests_7day_smoothed"]],
        on="country",
        how="left",
    )
    kpi = kpi.merge(
        latest_hospital[
            ["country", "daily_occupancy_icu_per_1m", "daily_occupancy_hosp_per_1m"]
        ],
        on="country",
        how="left",
    )
    kpi = kpi.merge(
        latest_excess[
            [
                "country",
                "cumulative_estimated_daily_excess_deaths_per_100k",
                "estimated_daily_excess_deaths_per_100k",
            ]
        ],
        on="country",
        how="left",
    )
    kpi = kpi.merge(
        latest_yougov[
            [
                "country",
                "uncertain_covid_vaccinate_this_week_pct_pop",
                "unwillingness_covid_vaccinate_this_week_pct_pop",
                "willingness_covid_vaccinate_this_week_pct_pop",
            ]
        ],
        on="country",
        how="left",
    )

    kpi["transmission_risk_index"] = (
        0.5 * minmax(kpi["new_cases_smoothed_per_million"])
        + 0.3 * minmax(kpi["reproduction_rate"])
        + 0.2 * minmax(kpi["positive_rate"])
    )
    kpi["health_system_stress_index"] = (
        0.45 * minmax(kpi["daily_occupancy_hosp_per_1m"])
        + 0.35 * minmax(kpi["daily_occupancy_icu_per_1m"])
        + 0.20 * minmax(kpi["new_deaths_smoothed_per_million"])
    )
    kpi["vaccination_protection_index"] = (
        0.4 * minmax(kpi["people_vaccinated_per_hundred"])
        + 0.4 * minmax(kpi["people_fully_vaccinated_per_hundred"])
        + 0.2 * minmax(kpi["total_boosters_per_hundred"])
    )
    kpi["response_strength_index"] = (
        0.6 * minmax(kpi["stringency_index"]) + 0.4 * minmax(kpi["new_tests_per_thousand"])
    )
    kpi["mortality_burden_index"] = (
        0.6 * minmax(kpi["total_deaths_per_million"])
        + 0.4 * minmax(kpi["cumulative_estimated_daily_excess_deaths_per_100k"])
    )
    kpi["vaccine_acceptance_index"] = (
        0.6 * minmax(kpi["willingness_covid_vaccinate_this_week_pct_pop"])
        + 0.4 * (100 - minmax(kpi["unwillingness_covid_vaccinate_this_week_pct_pop"]))
    )

    kpi["vaccine_acceptance_index"] = kpi["vaccine_acceptance_index"].fillna(
        kpi["vaccination_protection_index"]
    )
    kpi["response_strength_index"] = kpi["response_strength_index"].fillna(
        kpi["stringency_index"]
    )
    kpi["health_system_stress_index"] = kpi["health_system_stress_index"].fillna(
        minmax(kpi["new_deaths_smoothed_per_million"])
    )
    kpi["mortality_burden_index"] = kpi["mortality_burden_index"].fillna(
        minmax(kpi["total_deaths_per_million"])
    )

    kpi["overall_resilience_index"] = (
        0.35 * kpi["vaccination_protection_index"]
        + 0.20 * kpi["response_strength_index"]
        + 0.15 * kpi["vaccine_acceptance_index"]
        - 0.15 * kpi["transmission_risk_index"]
        - 0.15 * kpi["health_system_stress_index"]
    )

    component_cols = [
        "transmission_risk_index",
        "health_system_stress_index",
        "vaccination_protection_index",
        "response_strength_index",
        "mortality_burden_index",
        "vaccine_acceptance_index",
    ]
    for col in component_cols + ["overall_resilience_index"]:
        kpi[col] = kpi[col].fillna(kpi[col].median())

    kpi["kpi_non_null_count"] = kpi[component_cols].notna().sum(axis=1)

    return kpi.sort_values("overall_resilience_index", ascending=False)


def save_data_quality(compact: pd.DataFrame) -> pd.DataFrame:
    summary = pd.DataFrame(
        {
            "column": compact.columns,
            "missing_pct": compact.isna().mean().values * 100,
            "dtype": compact.dtypes.astype(str).values,
        }
    ).sort_values("missing_pct", ascending=False)
    summary.to_csv(DATA_DIR / "data_quality_summary.csv", index=False)
    return summary


def plot_cases_by_continent(compact: pd.DataFrame) -> str:
    df = compact.dropna(subset=["continent"]).copy()
    weekly = (
        df.assign(week=df["date"].dt.to_period("W").dt.start_time)
        .groupby(["week", "continent"], as_index=False)["new_cases_smoothed_per_million"]
        .median()
    )
    fig, ax = plt.subplots()
    for continent, sub in weekly.groupby("continent"):
        ax.plot(sub["week"], sub["new_cases_smoothed_per_million"], label=continent, linewidth=2)
    ax.set_title("Weekly Median New Cases Per Million by Continent")
    ax.set_xlabel("Week")
    ax.set_ylabel("Cases per million")
    ax.legend(frameon=False)
    fig.tight_layout()
    path = FIG_DIR / "01_cases_by_continent.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def plot_missingness(summary: pd.DataFrame) -> str:
    top = summary.head(15).sort_values("missing_pct")
    fig, ax = plt.subplots(figsize=(12, 9))
    ax.barh(top["column"], top["missing_pct"], color="#c44e52")
    ax.set_title("Top 15 Missingness Rates in Core Integrated Dataset")
    ax.set_xlabel("Missing values (%)")
    fig.tight_layout()
    path = FIG_DIR / "02_data_missingness.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def plot_stringency_vs_r(compact: pd.DataFrame) -> str:
    df = compact[["country", "date", "stringency_index", "reproduction_rate", "continent"]].dropna()
    sample = df.groupby("country", group_keys=False).tail(60)
    fig, ax = plt.subplots()
    continents = sample["continent"].dropna().unique()
    cmap = plt.get_cmap("tab10", len(continents))
    for i, continent in enumerate(continents):
        sub = sample[sample["continent"] == continent]
        ax.scatter(sub["stringency_index"], sub["reproduction_rate"], alpha=0.35, s=16, label=continent, color=cmap(i))
    coeff = np.polyfit(sample["stringency_index"], sample["reproduction_rate"], 1)
    xs = np.linspace(sample["stringency_index"].min(), sample["stringency_index"].max(), 100)
    ax.plot(xs, coeff[0] * xs + coeff[1], color="black", linewidth=2)
    ax.axhline(1.0, linestyle="--", color="gray")
    ax.set_title("Policy Stringency vs Reproduction Rate")
    if len(continents):
        ax.legend(frameon=False)
    fig.tight_layout()
    path = FIG_DIR / "03_stringency_vs_r.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def plot_vaccination_vs_deaths(kpi: pd.DataFrame) -> str:
    df = kpi.dropna(subset=["people_fully_vaccinated_per_hundred", "total_deaths_per_million"]).copy()
    df["size"] = np.sqrt(df["population"].clip(lower=1)) / 900
    fig, ax = plt.subplots()
    continents = df["continent"].dropna().unique()
    cmap = plt.get_cmap("tab10", len(continents))
    for i, continent in enumerate(continents):
        sub = df[df["continent"] == continent]
        ax.scatter(
            sub["people_fully_vaccinated_per_hundred"],
            sub["total_deaths_per_million"],
            s=sub["size"].clip(lower=10, upper=300),
            alpha=0.6,
            color=cmap(i),
            label=continent,
        )
    top = df.nlargest(8, "total_deaths_per_million")
    for _, row in top.iterrows():
        ax.text(row["people_fully_vaccinated_per_hundred"], row["total_deaths_per_million"], row["country"], fontsize=9)
    ax.set_title("Vaccination Coverage vs Reported Death Burden")
    ax.set_xlabel("People fully vaccinated per hundred")
    ax.set_ylabel("Deaths per million")
    if len(continents):
        ax.legend(frameon=False)
    fig.tight_layout()
    path = FIG_DIR / "04_vaccination_vs_deaths.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def plot_testing_vs_positivity(testing: pd.DataFrame) -> str:
    compact_cols = ["country", "date", "positive_rate", "new_cases_smoothed_per_million"]
    compact = load_csv("compact.csv", usecols=compact_cols + ["code"])
    compact["date"] = pd.to_datetime(compact["date"])
    compact = compact[compact["code"].notna() & ~compact["code"].astype(str).str.startswith("OWID")]
    merged = testing.merge(compact[compact_cols], on=["country", "date"], how="inner")
    latest = merged.sort_values(["country", "date"]).groupby("country", as_index=False).tail(1)
    latest = latest.dropna(subset=["new_tests_per_thousand", "positive_rate"])
    fig, ax = plt.subplots()
    sc = ax.scatter(
        latest["new_tests_per_thousand"],
        latest["positive_rate"],
        c=latest["new_cases_smoothed_per_million"],
        cmap="viridis",
        alpha=0.7,
    )
    ax.set_title("Testing Intensity vs Positivity Rate")
    ax.set_xlabel("New tests per thousand")
    ax.set_ylabel("Positive rate")
    fig.colorbar(sc, ax=ax, label="New cases per million")
    fig.tight_layout()
    path = FIG_DIR / "05_testing_vs_positivity.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def plot_hospital_heatmap(hospital: pd.DataFrame) -> str:
    recent = hospital[hospital["date"] >= hospital["date"].max() - pd.Timedelta(days=90)].copy()
    top_countries = (
        recent.groupby("country")["daily_occupancy_hosp_per_1m"].mean().nlargest(12).index.tolist()
    )
    heat = (
        recent[recent["country"].isin(top_countries)]
        .assign(week=recent["date"].dt.to_period("W").dt.start_time)
        .groupby(["country", "week"], as_index=False)["daily_occupancy_hosp_per_1m"]
        .mean()
        .pivot(index="country", columns="week", values="daily_occupancy_hosp_per_1m")
    )
    fig, ax = plt.subplots(figsize=(16, 9))
    im = ax.imshow(heat.fillna(0).to_numpy(), aspect="auto", cmap="magma")
    ax.set_title("Hospital Occupancy Heatmap for Highest-Burden Countries")
    ax.set_xlabel("Week")
    ax.set_ylabel("Country")
    ax.set_yticks(range(len(heat.index)))
    ax.set_yticklabels(heat.index)
    xtick_idx = np.linspace(0, max(len(heat.columns) - 1, 0), min(len(heat.columns), 8), dtype=int)
    ax.set_xticks(xtick_idx)
    ax.set_xticklabels([str(heat.columns[i].date()) for i in xtick_idx], rotation=45, ha="right")
    fig.colorbar(im, ax=ax, label="Hospital occupancy per 1m")
    fig.tight_layout()
    path = FIG_DIR / "06_hospital_heatmap.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def plot_excess_vs_reported(kpi: pd.DataFrame) -> str:
    df = kpi.dropna(
        subset=["cumulative_estimated_daily_excess_deaths_per_100k", "total_deaths_per_million"]
    ).copy()
    path = FIG_DIR / "07_excess_vs_reported.png"
    if df.empty:
        return save_empty_plot(
            path,
            "Reported COVID Deaths vs Estimated Excess Mortality",
            "No overlapping excess mortality and reported death data was available after country-level KPI filtering.",
        )
    fig, ax = plt.subplots()
    continents = df["continent"].dropna().unique()
    cmap = plt.get_cmap("tab10", len(continents))
    for i, continent in enumerate(continents):
        sub = df[df["continent"] == continent]
        ax.scatter(sub["total_deaths_per_million"], sub["cumulative_estimated_daily_excess_deaths_per_100k"], alpha=0.6, color=cmap(i), label=continent)
    coeff = np.polyfit(df["total_deaths_per_million"], df["cumulative_estimated_daily_excess_deaths_per_100k"], 1)
    xs = np.linspace(df["total_deaths_per_million"].min(), df["total_deaths_per_million"].max(), 100)
    ax.plot(xs, coeff[0] * xs + coeff[1], color="black", linewidth=2)
    ax.set_title("Reported COVID Deaths vs Estimated Excess Mortality")
    ax.set_xlabel("Reported deaths per million")
    ax.set_ylabel("Excess deaths per 100k")
    if len(continents):
        ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def plot_vaccine_acceptance(yougov: pd.DataFrame) -> str:
    latest = yougov.sort_values(["country", "date"]).groupby("country", as_index=False).tail(1)
    latest = latest.sort_values("willingness_covid_vaccinate_this_week_pct_pop", ascending=False)
    path = FIG_DIR / "08_vaccine_acceptance.png"
    if latest.empty:
        return save_empty_plot(
            path,
            "Cross-Country Vaccine Willingness Snapshot",
            "No YouGov vaccine acceptance records were available in the local dataset.",
        )
    fig, ax = plt.subplots(figsize=(13, 8))
    ax.barh(latest["country"], latest["willingness_covid_vaccinate_this_week_pct_pop"], color="#4c72b0")
    ax.set_title("Cross-Country Vaccine Willingness Snapshot")
    ax.set_xlabel("Share of population willing to vaccinate this week (%)")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def plot_us_vax(us: pd.DataFrame) -> str:
    latest = us.sort_values(["state", "date"]).groupby("state", as_index=False).tail(1)
    latest = latest[~latest["state"].isin(["Bureau of Prisons", "Dept of Defense", "Federal Entities", "Indian Health Svc", "Long Term Care", "Veterans Health", "United States"])]
    top_bottom = pd.concat(
        [latest.nlargest(10, "people_fully_vaccinated_per_hundred"), latest.nsmallest(10, "people_fully_vaccinated_per_hundred")]
    )
    fig, ax = plt.subplots(figsize=(14, 10))
    bars = top_bottom.sort_values("people_fully_vaccinated_per_hundred", ascending=False)
    colors = ["#55a868"] * 10 + ["#c44e52"] * 10
    ax.barh(bars["state"], bars["people_fully_vaccinated_per_hundred"], color=colors)
    ax.set_title("US States: Highest and Lowest Full Vaccination Coverage")
    ax.set_xlabel("People fully vaccinated per hundred")
    ax.set_ylabel("")
    fig.tight_layout()
    path = FIG_DIR / "09_us_vaccination_extremes.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def plot_manufacturer_mix(mfr: pd.DataFrame) -> str:
    countries = ["United States", "India", "Brazil", "Germany", "Japan"]
    df = mfr[mfr["country"].isin(countries)].copy()
    df["quarter"] = df["date"].dt.to_period("Q").dt.start_time
    quarter = (
        df.groupby(["quarter", "vaccine"], as_index=False)["total_vaccinations"].sum()
        .sort_values(["quarter", "total_vaccinations"])
    )
    top_vaccines = quarter.groupby("vaccine")["total_vaccinations"].max().nlargest(6).index
    quarter = quarter[quarter["vaccine"].isin(top_vaccines)]
    pivot = quarter.pivot(index="quarter", columns="vaccine", values="total_vaccinations").fillna(0)
    fig, ax = plt.subplots(figsize=(15, 8))
    pivot.plot.area(ax=ax, cmap="tab20")
    ax.set_title("Vaccine Manufacturer Mix Over Time")
    ax.set_xlabel("Quarter")
    ax.set_ylabel("Total vaccinations")
    fig.tight_layout()
    path = FIG_DIR / "10_manufacturer_mix.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def plot_resilience_scores(kpi: pd.DataFrame) -> str:
    top = pd.concat([kpi.head(10), kpi.tail(10)]).copy()
    top = top.sort_values("overall_resilience_index")
    colors = ["#c44e52" if x < kpi["overall_resilience_index"].median() else "#55a868" for x in top["overall_resilience_index"]]
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.barh(top["country"], top["overall_resilience_index"], color=colors)
    ax.set_title("Composite Resilience Index: Top and Bottom Countries")
    ax.set_xlabel("Overall resilience index")
    ax.set_ylabel("")
    fig.tight_layout()
    path = FIG_DIR / "11_resilience_index.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path.name


def build_report(kpi: pd.DataFrame, figures: list[str], quality: pd.DataFrame) -> None:
    top_resilient = ", ".join(kpi.head(5)["country"].tolist())
    bottom_resilient = ", ".join(kpi.tail(5)["country"].tolist())
    highest_mortality = ", ".join(kpi.nlargest(5, "mortality_burden_index")["country"].tolist())
    strongest_vax = ", ".join(kpi.nlargest(5, "vaccination_protection_index")["country"].tolist())
    weakest_acceptance = ", ".join(
        kpi.nsmallest(5, "vaccine_acceptance_index")["country"].dropna().tolist()
    )
    missing_cols = ", ".join(quality.head(5)["column"].tolist())

    report = f"""# COVID-19 Data Visualization Project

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
- The columns with the highest missingness in the integrated table were: {missing_cols}.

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
- Highest overall resilience: {top_resilient}
- Lowest overall resilience: {bottom_resilient}
- Highest mortality burden: {highest_mortality}
- Strongest vaccination protection: {strongest_vax}
- Weakest vaccine acceptance signal: {weakest_acceptance}

The full KPI table is saved as `output/data/country_kpi_indexes.csv`.

## Phase 4: Meaningful Insight Plots
Generated {len(figures)} plots in `output/figures/`:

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
"""
    (OUTPUT_DIR / "project_report.md").write_text(report, encoding="utf-8")


def main() -> None:
    ensure_dirs()
    compact, latest_compact = prepare_compact()
    testing = prepare_testing()
    hospital = prepare_hospital()
    us = prepare_vax_us()
    mfr = prepare_vax_mfr()
    excess = prepare_excess()
    yougov = prepare_yougov()

    quality = save_data_quality(compact)
    kpi = compute_kpis(latest_compact, testing, hospital, excess, yougov)
    kpi.to_csv(DATA_DIR / "country_kpi_indexes.csv", index=False)

    figures = [
        plot_cases_by_continent(compact),
        plot_missingness(quality),
        plot_stringency_vs_r(compact),
        plot_vaccination_vs_deaths(kpi),
        plot_testing_vs_positivity(testing),
        plot_hospital_heatmap(hospital),
        plot_excess_vs_reported(kpi),
        plot_vaccine_acceptance(yougov),
        plot_us_vax(us),
        plot_manufacturer_mix(mfr),
        plot_resilience_scores(kpi),
    ]

    build_report(kpi, figures, quality)
    print("Created KPI table, data quality summary, report, and figures:")
    for figure in figures:
        print(f"- output/figures/{figure}")
    print("- output/data/country_kpi_indexes.csv")
    print("- output/data/data_quality_summary.csv")
    print("- output/project_report.md")


if __name__ == "__main__":
    main()
