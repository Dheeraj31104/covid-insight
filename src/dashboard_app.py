from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from covid_viz_project import (
    compute_kpis,
    prepare_compact,
    prepare_excess,
    prepare_hospital,
    prepare_testing,
    prepare_vax_mfr,
    prepare_vax_us,
    prepare_yougov,
)


BASE_DIR = Path(__file__).resolve().parent.parent

st.set_page_config(
    page_title="COVID Insight Dashboard",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Colour palette (IBM Carbon colorblind-safe palette) ──────────────────────
# Source: IBM Design Language Viz Palette — safe for deuteranopia, protanopia,
# and tritanopia.  The 6 categorical hues below avoid red/green confusion.
IBM_BLUE    = "#648fff"   # IBM Blue 40
IBM_PURPLE  = "#785ef0"   # IBM Purple 50
IBM_MAGENTA = "#dc267f"   # IBM Magenta 60
IBM_ORANGE  = "#fe6100"   # IBM Orange 50
IBM_YELLOW  = "#ffb000"   # IBM Yellow 30
IBM_TEAL    = "#009d9a"   # IBM Teal 50

CONTINENT_COLORS = {
    "Africa":        IBM_YELLOW,
    "Asia":          IBM_BLUE,
    "Europe":        IBM_PURPLE,
    "North America": IBM_TEAL,
    "Oceania":       IBM_MAGENTA,
    "South America": IBM_ORANGE,
}

KPI_LABELS = {
    "transmission_risk_index": "Transmission Risk",
    "health_system_stress_index": "Health System Stress",
    "vaccination_protection_index": "Vaccination Protection",
    "response_strength_index": "Response Strength",
    "mortality_burden_index": "Mortality Burden",
    "vaccine_acceptance_index": "Vaccine Acceptance",
}

KPI_COLS = list(KPI_LABELS.keys())

EXPLORABLE_METRICS = {
    "New Cases / 1M":            "new_cases_smoothed_per_million",
    "New Deaths / 1M":           "new_deaths_smoothed_per_million",
    "Reproduction Rate":         "reproduction_rate",
    "Stringency Index":          "stringency_index",
    "Fully Vaccinated / 100":    "people_fully_vaccinated_per_hundred",
    "Total Deaths / 1M":         "total_deaths_per_million",
    "Transmission Risk Index":   "transmission_risk_index",
    "Vaccination Protection":    "vaccination_protection_index",
    "Mortality Burden":          "mortality_burden_index",
    "Response Strength":         "response_strength_index",
    "Overall Resilience":        "overall_resilience_index",
}

# Policy indicator metadata: (column, label, hex_color, max_ordinal_value)
POLICY_META = [
    ("c1m_school_closing",               "School Closing",        IBM_BLUE,    3),
    ("c2m_workplace_closing",            "Workplace Closing",     IBM_YELLOW,  3),
    ("c6m_stay_at_home_requirements",    "Stay-at-Home",          IBM_MAGENTA, 3),
    ("c8ev_international_travel_controls", "Travel Controls",     IBM_PURPLE,  4),
    ("h6m_facial_coverings",             "Mask Mandate",          IBM_TEAL,    4),
]


def _hex_rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


# ── CSS ───────────────────────────────────────────────────────────────────────
def apply_dashboard_style() -> None:
    st.markdown(
        """
        <style>
        /* Lock to light mode regardless of OS/browser preference */
        :root {
            color-scheme: light only;
            --bg-main: #f7f4ea;
            --bg-panel: rgba(255,255,255,0.92);
            --text-main: #172033;
            --text-muted: #475569;
            --border-soft: rgba(23,32,51,0.10);
            --accent-blue: #0f4c75;
            --accent-orange: #f77f00;
        }
        /* Override any dark-mode UA styles */
        @media (prefers-color-scheme: dark) {
            :root {
                color-scheme: light only;
                --bg-main: #f7f4ea;
                --bg-panel: rgba(255,255,255,0.92);
                --text-main: #172033;
                --text-muted: #475569;
                --border-soft: rgba(23,32,51,0.10);
                --accent-blue: #0f4c75;
                --accent-orange: #f77f00;
            }
            html, body, .stApp, [data-testid="stAppViewContainer"] {
                background: #f7f4ea !important;
                color: #172033 !important;
            }
        }
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(15,76,117,0.10), transparent 28%),
                radial-gradient(circle at top right, rgba(247,127,0,0.09), transparent 24%),
                linear-gradient(180deg, var(--bg-main) 0%, #f2efe4 100%);
            color: var(--text-main);
        }
        header[data-testid="stHeader"] {
            background: rgba(247,244,234,0.96) !important;
            border-bottom: 1px solid var(--border-soft);
        }
        header[data-testid="stHeader"] * { color: var(--text-main) !important; }
        .stAppToolbar, [data-testid="stToolbar"] { background: transparent !important; }
        .block-container { padding-top: 1.2rem; padding-bottom: 2rem; }

        /* Hero */
        .hero-title {
            font-size: 2.6rem;
            font-weight: 800;
            letter-spacing: -0.04em;
            line-height: 1.05;
            color: var(--text-main);
            margin-bottom: 0.2rem;
        }
        .hero-sub {
            font-size: 0.95rem;
            color: var(--text-muted);
            margin-bottom: 1rem;
        }
        .hero-badge {
            display: inline-block;
            background: var(--accent-blue);
            color: #fff !important;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            padding: 3px 10px;
            border-radius: 20px;
            margin-right: 6px;
        }

        /* Metric cards */
        .metric-card {
            background: var(--bg-panel);
            border: 1px solid var(--border-soft);
            border-radius: 16px;
            padding: 0.85rem 1rem;
            box-shadow: 0 6px 20px rgba(15,23,42,0.06);
            text-align: center;
        }
        .metric-label {
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: var(--text-muted);
            margin-bottom: 4px;
        }
        .metric-value {
            font-size: 1.85rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            color: var(--text-main);
        }
        .metric-sub {
            font-size: 0.72rem;
            color: var(--text-muted);
            margin-top: 2px;
        }

        /* Cards */
        .dashboard-card {
            background: var(--bg-panel);
            border: 1px solid var(--border-soft);
            border-radius: 18px;
            padding: 1rem 1.2rem;
            box-shadow: 0 10px 30px rgba(15,23,42,0.06);
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #ebe6d7 0%, #d9d1b8 100%);
            border-right: 1px solid var(--border-soft);
        }
        [data-testid="stSidebar"] * { color: var(--text-main) !important; }
        [data-baseweb="select"] > div {
            background: #fffaf0 !important;
            color: var(--text-main) !important;
            border: 1px solid var(--border-soft) !important;
        }
        [role="listbox"], div[data-baseweb="popover"], div[data-baseweb="menu"] {
            background: #ffffff !important;
            color: var(--text-main) !important;
        }
        div[data-baseweb="menu"] ul, div[data-baseweb="menu"] li,
        [role="option"] {
            background: #ffffff !important;
            color: #000 !important;
            display: block !important;
            width: 100% !important;
        }
        [role="option"]:hover, [role="option"][aria-selected="true"],
        div[data-baseweb="menu"] li:hover { background: #f3f4f6 !important; }
        [data-baseweb="tag"] {
            background: rgba(15,76,117,0.12) !important;
            color: #0f4c75 !important;
            border: 1px solid rgba(15,76,117,0.30) !important;
            font-weight: 600 !important;
        }
        [data-baseweb="tag"] span { color: #0f4c75 !important; }
        [data-baseweb="tag"] [role="button"] { color: #0f4c75 !important; }

        /* Charts */
        .stPlotlyChart, .stDataFrame {
            background: var(--bg-panel);
            border-radius: 18px;
            padding: 0.4rem;
            border: 1px solid var(--border-soft);
        }

        /* General text override */
        body, p, span, label, li, div, h1, h2, h3, h4, h5, h6 {
            color: var(--text-main);
        }
        [data-testid="stMetricValue"],
        [data-testid="stMetricLabel"],
        [data-testid="stMetricDelta"],
        [data-testid="stWidgetLabel"] {
            color: var(--text-main) !important;
        }

        /* Tabs — force dark text everywhere */
        [data-testid="stTabs"] button,
        [data-testid="stTabs"] button p,
        [data-testid="stTabs"] button span,
        [data-testid="stTabs"] [role="tab"],
        [data-testid="stTabs"] [role="tab"] p,
        [data-testid="stTabs"] [role="tab"] span,
        [data-testid="stTabContent"] *,
        [data-testid="stTabPanel"] * {
            color: var(--text-main) !important;
        }
        [data-testid="stTabs"] button {
            font-weight: 600;
            font-size: 0.85rem;
        }
        [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
            border-bottom: 2px solid var(--accent-blue) !important;
        }
        /* Expanders */
        [data-testid="stExpander"] summary *,
        [data-testid="stExpander"] * {
            color: var(--text-main) !important;
        }
        /* Subheaders, captions, dividers */
        [data-testid="stMarkdownContainer"] *,
        [data-testid="stCaption"] *,
        [data-testid="stSubheader"] * {
            color: var(--text-main) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_dashboard_data() -> dict[str, pd.DataFrame]:
    compact, latest_compact = prepare_compact()
    testing = prepare_testing()
    hospital = prepare_hospital()
    excess = prepare_excess()
    yougov = prepare_yougov()
    us = prepare_vax_us()
    mfr = prepare_vax_mfr()
    kpi = compute_kpis(latest_compact, testing, hospital, excess, yougov)
    return {
        "compact": compact,
        "testing": testing,
        "hospital": hospital,
        "excess": excess,
        "yougov": yougov,
        "us": us,
        "mfr": mfr,
        "kpi": kpi,
    }


# ── Helpers ───────────────────────────────────────────────────────────────────
def filter_kpi(kpi: pd.DataFrame, continents: list[str]) -> pd.DataFrame:
    if not continents:
        return kpi.copy()
    return kpi[kpi["continent"].isin(continents)].copy()


def apply_plot_style(fig: go.Figure, height: int | None = None) -> go.Figure:
    updates: dict = dict(
        font=dict(color="#172033", family="sans-serif"),
        title=dict(font=dict(color="#172033", size=15, family="sans-serif")),
        legend=dict(
            font=dict(color="#172033"),
            title=dict(font=dict(color="#172033")),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.65)",
    )
    axis_style = dict(
        title=dict(font=dict(color="#172033")),
        tickfont=dict(color="#172033"),
        color="#172033",
        gridcolor="rgba(23,32,51,0.12)",
        zerolinecolor="rgba(23,32,51,0.20)",
    )
    if height:
        updates["height"] = height
    fig.update_layout(**updates)
    if hasattr(fig.layout, "xaxis"):
        fig.update_xaxes(**axis_style)
        fig.update_yaxes(**axis_style)
    return fig


# ── Metric cards ──────────────────────────────────────────────────────────────
def build_hero_metrics(kpi: pd.DataFrame) -> None:
    cols = st.columns(6)
    metrics = [
        ("Countries", f"{kpi['country'].nunique():,}", "in dataset"),
        ("Avg Resilience", f"{kpi['overall_resilience_index'].mean():.1f}", "out of 100"),
        ("Avg Vaccination", f"{kpi['vaccination_protection_index'].mean():.1f}", "protection index"),
        ("Avg Transmission", f"{kpi['transmission_risk_index'].mean():.1f}", "risk index"),
        ("Avg Mortality", f"{kpi['mortality_burden_index'].mean():.1f}", "burden index"),
        ("Avg Acceptance", f"{kpi['vaccine_acceptance_index'].mean():.1f}", "vaccine acceptance"),
    ]
    for col, (label, value, sub) in zip(cols, metrics):
        col.markdown(
            f"""<div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-sub">{sub}</div>
            </div>""",
            unsafe_allow_html=True,
        )


# ── Charts ────────────────────────────────────────────────────────────────────

def chart_global_waves(compact: pd.DataFrame, continents: list[str], log_scale: bool = False) -> go.Figure:
    df = compact.dropna(subset=["continent"]).copy()
    if continents:
        df = df[df["continent"].isin(continents)]
    weekly = (
        df.assign(week=df["date"].dt.to_period("W").dt.start_time)
        .groupby(["week", "continent"], as_index=False)["new_cases_smoothed_per_million"]
        .median()
    )
    scale_note = " (log scale)" if log_scale else ""
    fig = px.line(
        weekly,
        x="week",
        y="new_cases_smoothed_per_million",
        color="continent",
        color_discrete_map=CONTINENT_COLORS,
        markers=False,
        title=f"Weekly Median Cases Per Million by Continent{scale_note}",
        labels={"week": "Week", "new_cases_smoothed_per_million": "Cases per million", "continent": "Continent"},
    )
    fig.update_traces(line=dict(width=2.5))
    if log_scale:
        fig.update_yaxes(type="log", title="Cases per million (log)")
    return apply_plot_style(fig, height=420)


def chart_world_spread(compact: pd.DataFrame, continents: list[str]) -> go.Figure:
    df = compact.dropna(subset=["code", "date"]).copy()
    if continents:
        df = df[df["continent"].isin(continents)]
    df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
    monthly = (
        df.groupby(["month", "country", "code", "continent"], as_index=False)[
            "new_cases_smoothed_per_million"
        ]
        .max()
        .fillna(0)
    )
    monthly["month_label"] = monthly["month"].dt.strftime("%Y-%m")
    fig = px.choropleth(
        monthly,
        locations="code",
        color="new_cases_smoothed_per_million",
        hover_name="country",
        animation_frame="month_label",
        color_continuous_scale="Blues",
        range_color=(0, monthly["new_cases_smoothed_per_million"].quantile(0.98)),
        title="Animated World Spread: Monthly Peak Cases Per Million",
        labels={"new_cases_smoothed_per_million": "Cases / 1M"},
    )
    fig.update_geos(
        showframe=False,
        showcoastlines=True,
        coastlinecolor="rgba(23,32,51,0.35)",
        showcountries=True,
        countrycolor="rgba(23,32,51,0.25)",
        showland=True,
        landcolor="rgb(248,245,236)",
        bgcolor="rgba(0,0,0,0)",
    )
    fig.update_layout(
        height=560,
        font=dict(color="#172033", family="sans-serif"),
        title=dict(font=dict(color="#172033")),
        paper_bgcolor="rgba(0,0,0,0)",
        coloraxis_colorbar=dict(title="Cases / 1M"),
    )
    return fig


def chart_variant_waves(compact: pd.DataFrame, continents: list[str]) -> go.Figure:
    df = compact.dropna(subset=["date"]).copy()
    if continents:
        df = df[df["continent"].isin(continents)]
    weekly = (
        df.assign(week=df["date"].dt.to_period("W").dt.start_time)
        .groupby("week", as_index=False)["new_cases_smoothed_per_million"]
        .median()
        .fillna(0)
    )
    fig = go.Figure()
    wave_periods = [
        ("First Global Wave",    "2020-03-01", "2020-06-30", "#edf5ff"),  # IBM Blue 10
        ("Alpha Wave",           "2020-11-01", "2021-02-28", "#f6f2ff"),  # IBM Purple 10
        ("Delta Wave",           "2021-06-01", "2021-11-30", "#fff0f7"),  # IBM Magenta 10
        ("Omicron Wave",         "2021-12-01", "2022-03-31", "#fff2e8"),  # IBM Orange 10
        ("BA.5 / Later Omicron", "2022-06-01", "2022-10-31", "#d9fbfb"),  # IBM Teal 10
        ("XBB / Later Resurgence","2022-11-01", "2023-03-31", "#fcf4d6"),  # IBM Yellow 10
    ]
    for label, start, end, color in wave_periods:
        fig.add_vrect(
            x0=start, x1=end, fillcolor=color, opacity=0.35, line_width=0,
            annotation_text=label, annotation_position="top left",
            annotation=dict(font=dict(size=10, color="#172033")),
        )
    fig.add_trace(
        go.Scatter(
            x=weekly["week"],
            y=weekly["new_cases_smoothed_per_million"],
            mode="lines",
            name="Median cases / 1M",
            line=dict(color=IBM_MAGENTA, width=2.5),
            fill="tozeroy",
            fillcolor="rgba(220,38,127,0.10)",
        )
    )
    fig.update_layout(
        title="COVID Pandemic Waves — Global Median Cases Per Million",
        xaxis_title="Week",
        yaxis_title="Median cases per million",
        height=450,
        showlegend=False,
    )
    return apply_plot_style(fig)


def chart_testing_vs_positivity(compact: pd.DataFrame, testing: pd.DataFrame, continents: list[str]) -> go.Figure:
    compact_subset = compact[["country", "date", "continent", "positive_rate", "new_cases_smoothed_per_million"]].copy()
    merged = testing.merge(compact_subset, on=["country", "date"], how="inner")
    latest = merged.sort_values(["country", "date"]).groupby("country", as_index=False).tail(1)
    latest = latest.dropna(subset=["new_tests_per_thousand", "positive_rate"])
    if continents:
        latest = latest[latest["continent"].isin(continents)]
    fig = px.scatter(
        latest,
        x="new_tests_per_thousand",
        y="positive_rate",
        color="continent",
        color_discrete_map=CONTINENT_COLORS,
        hover_name="country",
        size="new_cases_smoothed_per_million",
        size_max=22,
        title="Testing Intensity vs Positivity Rate",
        labels={
            "new_tests_per_thousand": "New tests per thousand",
            "positive_rate": "Positivity rate",
            "continent": "Continent",
        },
    )
    return apply_plot_style(fig, height=430)


def chart_excess_mortality(excess: pd.DataFrame, kpi: pd.DataFrame, continents: list[str]) -> go.Figure:
    scoped = kpi[["country", "continent", "total_deaths_per_million"]].drop_duplicates()
    df = excess.sort_values(["country", "date"]).groupby("country", as_index=False).tail(1)
    df = df.merge(scoped, on="country", how="left")
    df = df.dropna(subset=["cumulative_estimated_daily_excess_deaths_per_100k", "total_deaths_per_million"])
    if continents:
        df = df[df["continent"].isin(continents)]
    fig = px.scatter(
        df,
        x="total_deaths_per_million",
        y="cumulative_estimated_daily_excess_deaths_per_100k",
        color="continent",
        color_discrete_map=CONTINENT_COLORS,
        hover_name="country",
        title="Reported vs Excess Mortality (Latest Available)",
        labels={
            "total_deaths_per_million": "Reported deaths per million",
            "cumulative_estimated_daily_excess_deaths_per_100k": "Excess deaths per 100k",
            "continent": "Continent",
        },
    )
    fig.update_traces(marker=dict(size=9, opacity=0.8))
    return apply_plot_style(fig, height=440)


def chart_hospital_heatmap(hospital: pd.DataFrame, continents: list[str], kpi: pd.DataFrame) -> go.Figure:
    scoped = kpi[["country", "continent"]].drop_duplicates()
    recent = hospital.merge(scoped, on="country", how="left")
    if continents:
        recent = recent[recent["continent"].isin(continents)]
    recent = recent[recent["date"] >= recent["date"].max() - pd.Timedelta(days=120)]
    top_countries = recent.groupby("country")["daily_occupancy_hosp_per_1m"].mean().nlargest(14).index.tolist()
    heat = (
        recent[recent["country"].isin(top_countries)]
        .assign(week=recent["date"].dt.to_period("W").dt.start_time)
        .groupby(["country", "week"], as_index=False)["daily_occupancy_hosp_per_1m"]
        .mean()
        .pivot(index="country", columns="week", values="daily_occupancy_hosp_per_1m")
        .fillna(0)
    )
    fig = px.imshow(
        heat,
        aspect="auto",
        color_continuous_scale="Blues",
        title="Hospital Occupancy Heatmap (Recent 120 Days)",
        labels=dict(x="Week", y="Country", color="Hosp / 1M"),
    )
    return apply_plot_style(fig, height=460)


def chart_kpi_scatter(kpi: pd.DataFrame) -> go.Figure:
    plot_df = kpi.copy()
    plot_df["population"] = pd.to_numeric(plot_df["population"], errors="coerce")
    median_pop = plot_df["population"].median()
    if pd.isna(median_pop):
        median_pop = 1.0
    plot_df["population"] = plot_df["population"].fillna(median_pop).clip(lower=1)
    plot_df = plot_df.dropna(subset=["vaccination_protection_index", "mortality_burden_index", "population", "continent", "country"])
    fig = px.scatter(
        plot_df,
        x="vaccination_protection_index",
        y="mortality_burden_index",
        color="continent",
        color_discrete_map=CONTINENT_COLORS,
        size="population",
        hover_name="country",
        title="Vaccination Protection vs Mortality Burden",
        labels={
            "vaccination_protection_index": "Vaccination protection index",
            "mortality_burden_index": "Mortality burden index",
            "continent": "Continent",
        },
        size_max=28,
    )
    return apply_plot_style(fig, height=440)


def chart_continent_kpi_comparison(kpi: pd.DataFrame) -> go.Figure:
    continent_avg = (
        kpi.groupby("continent")[KPI_COLS]
        .mean()
        .round(1)
        .reset_index()
    )
    melted = continent_avg.melt(id_vars="continent", value_vars=KPI_COLS, var_name="kpi", value_name="score")
    melted["kpi_label"] = melted["kpi"].map(KPI_LABELS)
    fig = px.bar(
        melted,
        x="score",
        y="kpi_label",
        color="continent",
        color_discrete_map=CONTINENT_COLORS,
        barmode="group",
        orientation="h",
        title="Average KPI Scores by Continent",
        labels={"score": "Index score (0–100)", "kpi_label": "", "continent": "Continent"},
    )
    fig.update_layout(yaxis=dict(categoryorder="array", categoryarray=list(KPI_LABELS.values())))
    return apply_plot_style(fig, height=460)


def chart_resilience_rank(kpi: pd.DataFrame, top_n: int) -> go.Figure:
    top = kpi.nlargest(top_n, "overall_resilience_index").sort_values("overall_resilience_index")
    top["continent_color"] = top["continent"].map(CONTINENT_COLORS).fillna("#8d8d8d")
    fig = px.bar(
        top,
        x="overall_resilience_index",
        y="country",
        orientation="h",
        color="continent",
        color_discrete_map=CONTINENT_COLORS,
        title=f"Top {top_n} Countries by Overall Resilience Index",
        labels={"overall_resilience_index": "Resilience index", "country": "", "continent": "Continent"},
        hover_data={"continent": True},
    )
    fig.update_layout(showlegend=True)
    return apply_plot_style(fig, height=max(380, top_n * 30))


def chart_country_trends(compact: pd.DataFrame, country: str, log_scale: bool = False) -> go.Figure:
    df = compact[compact["country"] == country].sort_values("date").copy()
    # clip negatives so log scale doesn't error
    for col in ["new_cases_smoothed_per_million", "new_deaths_smoothed_per_million", "people_fully_vaccinated_per_hundred"]:
        if col in df.columns:
            df[col] = df[col].clip(lower=0.01 if log_scale else None)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["new_cases_smoothed_per_million"],
        mode="lines", name="Cases / 1M",
        line=dict(color=IBM_BLUE, width=2.5),
        fill="tozeroy" if not log_scale else None,
        fillcolor="rgba(100,143,255,0.08)",
    ))
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["new_deaths_smoothed_per_million"],
        mode="lines", name="Deaths / 1M",
        line=dict(color=IBM_MAGENTA, width=2),
    ))
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["people_fully_vaccinated_per_hundred"],
        mode="lines", name="Fully vaccinated / 100",
        line=dict(color=IBM_TEAL, width=2, dash="dash"),
    ))
    scale_note = " (log scale)" if log_scale else ""
    fig.update_layout(
        title=f"{country} — Cases, Deaths & Vaccination Over Time{scale_note}",
        height=440,
        xaxis_title="Date",
        yaxis_title="Value (log)" if log_scale else "Value",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    if log_scale:
        fig.update_yaxes(type="log")
    return apply_plot_style(fig)


def chart_country_radar(kpi: pd.DataFrame, country: str) -> go.Figure:
    row = kpi[kpi["country"] == country]
    if row.empty:
        fig = go.Figure()
        fig.update_layout(title=f"No KPI data for {country}", height=400)
        return apply_plot_style(fig)
    values = [float(row[c].iloc[0]) for c in KPI_COLS]
    labels = list(KPI_LABELS.values())
    # close the loop
    values_closed = values + [values[0]]
    labels_closed = labels + [labels[0]]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_closed,
        theta=labels_closed,
        fill="toself",
        name=country,
        line=dict(color=IBM_BLUE, width=2),
        fillcolor="rgba(100,143,255,0.18)",
    ))
    # Add world average as reference
    avg_values = [float(kpi[c].mean()) for c in KPI_COLS]
    avg_closed = avg_values + [avg_values[0]]
    fig.add_trace(go.Scatterpolar(
        r=avg_closed,
        theta=labels_closed,
        fill="toself",
        name="World avg",
        line=dict(color=IBM_TEAL, width=1.5, dash="dot"),
        fillcolor="rgba(0,157,154,0.10)",
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], tickfont=dict(color="#475569", size=10)),
            angularaxis=dict(tickfont=dict(color="#172033", size=11)),
            bgcolor="rgba(255,255,255,0.6)",
        ),
        title=f"{country} — KPI Profile vs World Average",
        height=440,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.12, xanchor="center", x=0.5),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#172033"),
    )
    return fig


def chart_vax_acceptance(yougov: pd.DataFrame) -> go.Figure:
    latest = yougov.sort_values(["country", "date"]).groupby("country", as_index=False).tail(1)
    latest = latest.sort_values("willingness_covid_vaccinate_this_week_pct_pop")
    fig = px.bar(
        latest,
        x="willingness_covid_vaccinate_this_week_pct_pop",
        y="country",
        orientation="h",
        title="Vaccine Willingness by Country (Latest Available)",
        labels={
            "willingness_covid_vaccinate_this_week_pct_pop": "Population willing to vaccinate (%)",
            "country": "",
        },
        color="willingness_covid_vaccinate_this_week_pct_pop",
        color_continuous_scale="Blues",
    )
    fig.update_layout(coloraxis_showscale=False)
    return apply_plot_style(fig, height=460)


def chart_us_states(us: pd.DataFrame) -> go.Figure:
    excluded = {"Bureau of Prisons", "Dept of Defense", "Federal Entities", "Indian Health Svc", "Long Term Care", "Veterans Health", "United States"}
    latest = us.sort_values(["state", "date"]).groupby("state", as_index=False).tail(1)
    latest = latest[~latest["state"].isin(excluded)]
    top10 = latest.nlargest(10, "people_fully_vaccinated_per_hundred")
    bot10 = latest.nsmallest(10, "people_fully_vaccinated_per_hundred")
    top10 = top10.copy(); top10["group"] = "Top coverage"
    bot10 = bot10.copy(); bot10["group"] = "Low coverage"
    combined = pd.concat([top10, bot10]).sort_values("people_fully_vaccinated_per_hundred")
    fig = px.bar(
        combined,
        x="people_fully_vaccinated_per_hundred",
        y="state",
        color="group",
        orientation="h",
        title="US States: Vaccination Coverage Extremes",
        labels={"people_fully_vaccinated_per_hundred": "Fully vaccinated per hundred", "state": ""},
        color_discrete_map={"Top coverage": IBM_TEAL, "Low coverage": IBM_ORANGE},
    )
    return apply_plot_style(fig, height=460)


def chart_manufacturer_mix(mfr: pd.DataFrame, selected_country: str) -> go.Figure:
    df = mfr[mfr["country"] == selected_country].copy()
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title=f"No manufacturer data for {selected_country}", height=400)
        return apply_plot_style(fig)
    df["quarter"] = df["date"].dt.to_period("Q").dt.start_time
    quarter = df.groupby(["quarter", "vaccine"], as_index=False)["total_vaccinations"].sum()
    top_vaccines = quarter.groupby("vaccine")["total_vaccinations"].max().nlargest(6).index
    quarter = quarter[quarter["vaccine"].isin(top_vaccines)]
    fig = px.area(
        quarter,
        x="quarter",
        y="total_vaccinations",
        color="vaccine",
        title=f"{selected_country} — Vaccine Manufacturer Mix Over Time",
        labels={"quarter": "Quarter", "total_vaccinations": "Total vaccinations", "vaccine": "Vaccine"},
    )
    return apply_plot_style(fig, height=440)


# ── Policy timeline ───────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_policy_data() -> pd.DataFrame:
    needed = ["country", "date", "stringency_index"] + [m[0] for m in POLICY_META]
    pq = BASE_DIR / "data" / "oxcgrt_policy.parquet"
    csv = BASE_DIR / "oxcgrt_policy.csv"
    if pq.exists():
        df = pd.read_parquet(pq, columns=needed)
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        return df
    if csv.exists():
        return pd.read_csv(csv, usecols=needed, parse_dates=["date"])
    return pd.DataFrame()


def chart_policy_r_timeline(compact: pd.DataFrame, policy: pd.DataFrame, country: str) -> go.Figure:
    if policy.empty:
        fig = go.Figure()
        fig.update_layout(title="Policy data not available", height=500)
        return apply_plot_style(fig)

    comp_c = (
        compact[compact["country"] == country][["date", "reproduction_rate"]]
        .dropna(subset=["reproduction_rate"])
        .sort_values("date")
    )
    pol_cols = ["country", "date", "stringency_index"] + [m[0] for m in POLICY_META]
    existing_pol_cols = [c for c in pol_cols if c in policy.columns]
    pol_c = policy[policy["country"] == country][existing_pol_cols].sort_values("date")

    merged = pol_c.merge(comp_c, on="date", how="inner")
    if merged.empty:
        fig = go.Figure()
        fig.update_layout(title=f"No overlapping policy + R data for {country}", height=500)
        return apply_plot_style(fig)

    # 7-day smoothed R
    merged["r_smooth"] = merged["reproduction_rate"].rolling(7, min_periods=1).mean()

    n_policies = len(POLICY_META)
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        row_heights=[0.62, 0.38],
        vertical_spacing=0.05,
        specs=[[{"secondary_y": True}], [{"secondary_y": False}]],
        subplot_titles=[
            f"{country} — Reproduction Rate vs Policy Stringency",
            "Individual Policy Intensities",
        ],
    )

    # ── Row 1: Stringency filled area (right y-axis) ──────────────────────────
    fig.add_trace(
        go.Scatter(
            x=merged["date"], y=merged["stringency_index"],
            mode="lines", name="Stringency Index",
            line=dict(color="rgba(100,143,255,0.5)", width=1.2),
            fill="tozeroy", fillcolor="rgba(100,143,255,0.09)",
            hovertemplate="%{x|%d %b %Y}<br>Stringency: %{y:.0f}<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )

    # ── Row 1: R rate bold line (left y-axis) ────────────────────────────────
    fig.add_trace(
        go.Scatter(
            x=merged["date"], y=merged["r_smooth"],
            mode="lines", name="Reproduction Rate (R)",
            line=dict(color=IBM_MAGENTA, width=2.5),
            hovertemplate="%{x|%d %b %Y}<br>R = %{y:.2f}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )

    # R = 1 threshold
    fig.add_hline(
        y=1.0,
        line=dict(color=IBM_MAGENTA, dash="dot", width=1.2),
        annotation_text="R = 1 (threshold)",
        annotation_position="bottom right",
        annotation_font=dict(color=IBM_MAGENTA, size=10),
        row=1, col=1,
    )

    # ── Row 2: Individual policy intensity bands ──────────────────────────────
    for i, (col, label, color, max_val) in enumerate(POLICY_META):
        if col not in merged.columns:
            continue
        offset = float(i)
        vals = merged[col].fillna(0).clip(0, max_val) / max_val + offset
        baseline = [offset] * len(merged)

        # invisible baseline so fill works correctly
        fig.add_trace(
            go.Scatter(
                x=merged["date"], y=baseline,
                mode="lines", line=dict(width=0, color=color),
                showlegend=False, hoverinfo="skip",
            ),
            row=2, col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=merged["date"], y=vals,
                mode="lines", name=label,
                line=dict(color=color, width=1),
                fill="tonexty",
                fillcolor=_hex_rgba(color, 0.45),
                customdata=(vals - offset).values.reshape(-1, 1),
                hovertemplate=f"%{{x|%d %b %Y}}<br>{label}: %{{customdata[0]:.0%}}<extra></extra>",
            ),
            row=2, col=1,
        )

    # Y-axis labels in policy panel
    tick_vals = [i + 0.5 for i in range(n_policies)]
    tick_text = [m[1] for m in POLICY_META]

    fig.update_yaxes(
        title_text="Reproduction Rate (R)",
        title=dict(font=dict(color="#172033")),
        tickfont=dict(color="#172033"),
        gridcolor="rgba(23,32,51,0.12)",
        row=1, col=1, secondary_y=False,
    )
    fig.update_yaxes(
        title_text="Stringency (0–100)",
        title=dict(font=dict(color="rgba(100,143,255,0.85)")),
        tickfont=dict(color="rgba(100,143,255,0.85)"),
        range=[0, 105],
        showgrid=False,
        row=1, col=1, secondary_y=True,
    )
    fig.update_yaxes(
        tickvals=tick_vals,
        ticktext=tick_text,
        tickfont=dict(size=10, color="#172033"),
        range=[-0.1, n_policies],
        showgrid=False,
        row=2, col=1,
    )
    fig.update_xaxes(showticklabels=False, row=1, col=1)
    fig.update_xaxes(title_text="Date", title=dict(font=dict(color="#172033")), row=2, col=1)

    fig.update_layout(
        height=580,
        hovermode="x unified",
        legend=dict(
            orientation="h", y=-0.14, x=0, xanchor="left",
            font=dict(color="#172033", size=11),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(255,255,255,0.65)",
        font=dict(color="#172033", family="sans-serif"),
    )
    return fig


# ── ⚔️  Country vs Country Battle ────────────────────────────────────────────
def chart_country_battle(kpi: pd.DataFrame, c1: str, c2: str) -> go.Figure:
    r1 = kpi[kpi["country"] == c1]
    r2 = kpi[kpi["country"] == c2]
    if r1.empty or r2.empty:
        fig = go.Figure()
        fig.update_layout(title="Select two different countries", height=420)
        return apply_plot_style(fig)

    all_cols = ["overall_resilience_index"] + KPI_COLS
    all_labels = ["Overall Resilience"] + list(KPI_LABELS.values())
    v1 = [float(r1[c].iloc[0]) for c in all_cols]
    v2 = [float(r2[c].iloc[0]) for c in all_cols]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=all_labels, x=v1, name=c1, orientation="h",
        marker=dict(color=IBM_BLUE, opacity=0.85),
        text=[f"{v:.1f}" for v in v1], textposition="outside",
    ))
    fig.add_trace(go.Bar(
        y=all_labels, x=v2, name=c2, orientation="h",
        marker=dict(color=IBM_YELLOW, opacity=0.85),
        text=[f"{v:.1f}" for v in v2], textposition="outside",
    ))
    fig.update_layout(
        barmode="group", height=480,
        title=f"⚔️  {c1}  vs  {c2} — KPI Head-to-Head",
        xaxis=dict(range=[0, 115]),
        legend=dict(orientation="h", y=1.06, x=0.5, xanchor="center"),
    )
    return apply_plot_style(fig)


def build_battle_scoreboard(kpi: pd.DataFrame, c1: str, c2: str) -> None:
    """Render win/loss metric cards for each KPI."""
    r1 = kpi[kpi["country"] == c1]
    r2 = kpi[kpi["country"] == c2]
    if r1.empty or r2.empty:
        return

    # For "burden" and "risk" indexes lower is better
    lower_better = {"transmission_risk_index", "health_system_stress_index", "mortality_burden_index"}

    cols = st.columns(len(KPI_COLS))
    for col_ui, kpi_col in zip(cols, KPI_COLS):
        v1 = float(r1[kpi_col].iloc[0])
        v2 = float(r2[kpi_col].iloc[0])
        if kpi_col in lower_better:
            winner = c1 if v1 < v2 else c2
        else:
            winner = c1 if v1 > v2 else c2
        label = KPI_LABELS[kpi_col]
        badge_color = IBM_BLUE if winner == c1 else IBM_YELLOW
        col_ui.markdown(
            f"""<div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value" style="font-size:1.1rem;color:{badge_color};">{winner}</div>
                <div class="metric-sub">{v1:.1f} vs {v2:.1f}</div>
            </div>""",
            unsafe_allow_html=True,
        )


# ── 🏆  Pandemic Leaderboard ──────────────────────────────────────────────────
def chart_leaderboard(kpi: pd.DataFrame, metric_col: str, metric_label: str, n: int) -> go.Figure:
    lower_better = {"transmission_risk_index", "health_system_stress_index", "mortality_burden_index"}
    ascending = metric_col in lower_better
    top = (
        kpi[["country", "continent", metric_col]].dropna()
        .sort_values(metric_col, ascending=ascending)
        .head(n)
    )
    if not ascending:
        top = top.sort_values(metric_col, ascending=True)  # plot low→high so best is at top

    medal_colors = ["#FFD700", "#C0C0C0", "#CD7F32"]  # gold, silver, bronze
    bar_colors = [
        medal_colors[i] if i < 3
        else CONTINENT_COLORS.get(row["continent"], "#8d8d8d")
        for i, (_, row) in enumerate(top.iloc[::-1].iterrows())
    ]

    fig = go.Figure(go.Bar(
        x=top[metric_col],
        y=top["country"],
        orientation="h",
        marker=dict(color=bar_colors[::-1]),
        text=[f"{v:.1f}" for v in top[metric_col]],
        textposition="outside",
        hovertemplate="%{y}<br>" + metric_label + ": %{x:.1f}<extra></extra>",
    ))
    direction = "lowest" if ascending else "highest"
    fig.update_layout(
        title=f"🏆 Leaderboard — Top {n} countries by {direction} {metric_label}",
        xaxis=dict(range=[0, top[metric_col].max() * 1.18]),
        height=max(380, n * 28),
    )
    return apply_plot_style(fig)


# ── 🔬  Policy Effectiveness Score ────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def compute_policy_effectiveness(compact: pd.DataFrame, policy: pd.DataFrame) -> pd.DataFrame:
    if policy.empty:
        return pd.DataFrame()
    pol = policy[["country", "date", "stringency_index"]].dropna()
    r_data = compact[["country", "date", "reproduction_rate"]].dropna()
    merged = pol.merge(r_data, on=["country", "date"], how="inner")
    results = []
    for country, grp in merged.groupby("country"):
        grp = grp.sort_values("date")
        strict = grp[grp["stringency_index"] >= 60]
        if strict.empty:
            continue
        t0 = strict.iloc[0]["date"]
        window = pd.Timedelta(days=21)
        before = grp[(grp["date"] >= t0 - window) & (grp["date"] < t0)]["reproduction_rate"]
        after  = grp[(grp["date"] > t0) & (grp["date"] <= t0 + window)]["reproduction_rate"]
        if len(before) < 5 or len(after) < 5:
            continue
        results.append({
            "country": country,
            "r_before": before.mean(),
            "r_after":  after.mean(),
            "r_drop":   before.mean() - after.mean(),
            "first_strict_date": t0.strftime("%b %Y"),
        })
    return pd.DataFrame(results)


def chart_policy_effectiveness(eff_df: pd.DataFrame, n: int = 20) -> go.Figure:
    if eff_df.empty:
        fig = go.Figure()
        fig.update_layout(title="No policy effectiveness data available", height=460)
        return apply_plot_style(fig)
    top = eff_df.nlargest(n, "r_drop").sort_values("r_drop", ascending=True)
    colors = [IBM_TEAL if v > 0 else IBM_ORANGE for v in top["r_drop"]]
    fig = go.Figure(go.Bar(
        x=top["r_drop"],
        y=top["country"],
        orientation="h",
        marker=dict(color=colors),
        customdata=top[["r_before", "r_after", "first_strict_date"]].values,
        hovertemplate=(
            "%{y}<br>R before: %{customdata[0]:.2f}<br>"
            "R after: %{customdata[1]:.2f}<br>"
            "Policy tightened: %{customdata[2]}<extra></extra>"
        ),
    ))
    fig.add_vline(x=0, line=dict(color="#172033", dash="dash", width=1))
    fig.update_layout(
        title="🔬 Policy Effectiveness — R Drop in 3 Weeks After Stringency ≥ 60",
        xaxis_title="R reduction (positive = virus slowed down)",
        height=max(420, n * 26),
    )
    return apply_plot_style(fig)


# ── 🏎️  Vaccination Race ──────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def build_vax_race_frames(compact: pd.DataFrame, n: int = 15) -> list[dict]:
    df = compact[["country", "date", "people_fully_vaccinated_per_hundred", "continent"]].dropna()
    df = df[df["continent"].notna()]
    df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
    monthly = df.groupby(["month", "country", "continent"])["people_fully_vaccinated_per_hundred"].max().reset_index()
    country_cont = monthly[["country", "continent"]].drop_duplicates().set_index("country")["continent"].to_dict()
    pivot = monthly.pivot(index="country", columns="month", values="people_fully_vaccinated_per_hundred").ffill(axis=1)
    all_months = sorted(pivot.columns)
    frames = []
    for month in all_months:
        if month not in pivot.columns:
            continue
        col_data = pivot[month].dropna().nlargest(n).sort_values(ascending=True)
        frames.append({
            "month": month.strftime("%Y-%m"),
            "countries": col_data.index.tolist(),
            "values": col_data.values.tolist(),
            "colors": [CONTINENT_COLORS.get(country_cont.get(c, ""), "#8d8d8d") for c in col_data.index],
        })
    return frames


def chart_vaccination_race(frames: list[dict], n: int = 15) -> go.Figure:
    if not frames:
        fig = go.Figure()
        fig.update_layout(title="No vaccination data", height=500)
        return apply_plot_style(fig)
    first = frames[0]
    fig = go.Figure(
        data=[go.Bar(
            x=first["values"], y=first["countries"], orientation="h",
            marker=dict(color=first["colors"]),
            text=[f"{v:.1f}%" for v in first["values"]], textposition="outside",
        )],
        layout=go.Layout(
            title=f"🏎️  Vaccination Race — Top {n} Countries",
            xaxis=dict(range=[0, 108], title="Fully vaccinated per hundred"),
            yaxis=dict(title="", autorange=True),
            height=max(420, n * 30),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(255,255,255,0.65)",
            font=dict(color="#172033", family="sans-serif"),
            updatemenus=[dict(
                type="buttons", showactive=False,
                y=1.08, x=0.5, xanchor="center",
                buttons=[
                    dict(label="▶ Play", method="animate",
                         args=[None, {"frame": {"duration": 400, "redraw": True}, "fromcurrent": True}]),
                    dict(label="⏸ Pause", method="animate",
                         args=[[None], {"frame": {"duration": 0, "redraw": False}, "mode": "immediate"}]),
                ],
            )],
            sliders=[dict(
                steps=[dict(
                    args=[[f"f{i}"], {"frame": {"duration": 400, "redraw": True}, "mode": "immediate"}],
                    label=fd["month"], method="animate",
                ) for i, fd in enumerate(frames)],
                active=0, x=0, y=-0.08, len=1.0,
                currentvalue=dict(prefix="Month: ", visible=True, font=dict(color="#172033")),
                font=dict(color="#172033"),
            )],
        ),
        frames=[
            go.Frame(
                data=[go.Bar(
                    x=fd["values"], y=fd["countries"], orientation="h",
                    marker=dict(color=fd["colors"]),
                    text=[f"{v:.1f}%" for v in fd["values"]], textposition="outside",
                )],
                name=f"f{i}",
            )
            for i, fd in enumerate(frames)
        ],
    )
    return fig


# ── 📊  Correlation Explorer ───────────────────────────────────────────────────
def chart_correlation_explorer(kpi: pd.DataFrame, x_col: str, y_col: str, x_label: str, y_label: str) -> go.Figure:
    df = kpi[["country", "continent", x_col, y_col]].dropna()
    if df.empty or x_col == y_col:
        fig = go.Figure()
        fig.update_layout(title="Select two different metrics", height=440)
        return apply_plot_style(fig)
    corr = df[x_col].corr(df[y_col])
    fig = px.scatter(
        df, x=x_col, y=y_col, color="continent",
        color_discrete_map=CONTINENT_COLORS,
        hover_name="country",
        title=f"📊 Correlation Explorer — r = {corr:+.3f}",
        labels={x_col: x_label, y_col: y_label, "continent": "Continent"},
        trendline=None,
    )
    fig.update_traces(marker=dict(size=9, opacity=0.8))
    fig.add_annotation(
        text=f"Pearson r = {corr:+.3f}",
        xref="paper", yref="paper", x=0.98, y=0.98,
        showarrow=False, font=dict(size=13, color="#172033"),
        bgcolor="rgba(255,255,255,0.85)", bordercolor="rgba(23,32,51,0.15)", borderwidth=1,
        xanchor="right",
    )
    return apply_plot_style(fig, height=460)


# ── 🗺️  COVID Arrival Map ──────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def compute_arrival_map(compact: pd.DataFrame) -> pd.DataFrame:
    df = compact[["country", "code", "date", "total_cases_per_million"]].dropna(
        subset=["total_cases_per_million", "code"]
    )
    # ≥1 case per million ≈ virus firmly arrived (avoids noise of first single report)
    arrival = (
        df[df["total_cases_per_million"] >= 1]
        .groupby(["country", "code"])["date"]
        .min()
        .reset_index()
    )
    arrival.columns = ["country", "code", "arrival_date"]
    arrival["days_after_first"] = (arrival["arrival_date"] - arrival["arrival_date"].min()).dt.days
    arrival["date_label"] = arrival["arrival_date"].dt.strftime("%b %d, %Y")
    return arrival


def chart_covid_arrival_map(arrival: pd.DataFrame) -> go.Figure:
    if arrival.empty:
        fig = go.Figure()
        fig.update_layout(title="No arrival data", height=500)
        return apply_plot_style(fig)
    fig = px.choropleth(
        arrival,
        locations="code",
        color="days_after_first",
        hover_name="country",
        color_continuous_scale="Blues",
        title="🗺️  When Did COVID-19 Arrive? (First 1 Case per Million)",
        labels={"days_after_first": "Days after first global case"},
        custom_data=["date_label"],
    )
    fig.update_traces(
        hovertemplate="<b>%{hovertext}</b><br>First 100 cases: %{customdata[0]}<extra></extra>"
    )
    fig.update_geos(
        showframe=False, showcoastlines=True,
        coastlinecolor="rgba(23,32,51,0.3)",
        showcountries=True, countrycolor="rgba(23,32,51,0.2)",
        showland=True, landcolor="rgb(248,245,236)",
        bgcolor="rgba(0,0,0,0)",
    )
    fig.update_layout(
        height=520,
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#172033", family="sans-serif"),
        coloraxis_colorbar=dict(title="Days", tickfont=dict(color="#172033")),
    )
    return fig


# ── 🌍  Resilience Atlas ──────────────────────────────────────────────────────
def chart_resilience_atlas(kpi: pd.DataFrame, compact: pd.DataFrame) -> go.Figure:
    if "code" not in kpi.columns:
        codes = compact[["country", "code"]].drop_duplicates().dropna(subset=["code"])
        df = kpi.merge(codes, on="country", how="left")
    else:
        df = kpi.copy()
    df = df.dropna(subset=["code", "overall_resilience_index"])
    hover_cols = ["overall_resilience_index", "vaccination_protection_index",
                  "transmission_risk_index", "mortality_burden_index",
                  "response_strength_index", "vaccine_acceptance_index"]
    existing = [c for c in hover_cols if c in df.columns]
    fig = px.choropleth(
        df,
        locations="code",
        color="overall_resilience_index",
        hover_name="country",
        color_continuous_scale=[[0, IBM_ORANGE], [0.5, "#f4f4f4"], [1, IBM_BLUE]],
        range_color=[df["overall_resilience_index"].quantile(0.05),
                     df["overall_resilience_index"].quantile(0.95)],
        title="🌍  Resilience Atlas — Overall Pandemic Resilience Index by Country",
        labels={"overall_resilience_index": "Resilience Index"},
        custom_data=existing,
    )
    hover_parts = ["<b>%{hovertext}</b>", "Resilience: %{customdata[0]:.1f}"]
    for i, col in enumerate(existing[1:], 1):
        hover_parts.append(f"{KPI_LABELS.get(col, col)}: %{{customdata[{i}]:.1f}}")
    fig.update_traces(hovertemplate="<br>".join(hover_parts) + "<extra></extra>")
    fig.update_geos(
        showframe=False, showcoastlines=True,
        coastlinecolor="rgba(23,32,51,0.3)",
        showcountries=True, countrycolor="rgba(23,32,51,0.2)",
        showland=True, landcolor="rgb(240,237,228)",
        bgcolor="rgba(0,0,0,0)",
    )
    fig.update_layout(
        height=520,
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#172033", family="sans-serif"),
        coloraxis_colorbar=dict(title="Resilience", tickfont=dict(color="#172033")),
    )
    return fig


# ── Main render ───────────────────────────────────────────────────────────────
def render_dashboard() -> None:
    apply_dashboard_style()
    data = load_dashboard_data()

    compact  = data["compact"]
    testing  = data["testing"]
    hospital = data["hospital"]
    excess   = data["excess"]
    yougov   = data["yougov"]
    us       = data["us"]
    mfr      = data["mfr"]
    kpi      = data["kpi"]

    # ── Sidebar ──────────────────────────────────────────────────────────────
    continent_options = sorted(kpi["continent"].dropna().unique().tolist())
    with st.sidebar:
        st.markdown("## COVID Insight")
        st.caption("Use the filters below to explore different views of the data.")
        st.divider()

        with st.expander("🌍 Geography", expanded=True):
            selected_continents = st.multiselect(
                "Continents", continent_options, default=continent_options,
                help="Filter all charts by continent"
            )

        with st.expander("📊 Rankings", expanded=True):
            top_n = st.slider("Countries to rank", min_value=5, max_value=30, value=15, step=1)

        with st.expander("🔬 Country Analysis", expanded=True):
            selected_country = st.selectbox(
                "Drill-down country", sorted(kpi["country"].tolist()), index=0,
                help="Select a country for detailed KPI analysis"
            )
            manufacturer_country = st.selectbox(
                "Vaccine mix country",
                sorted(mfr["country"].dropna().unique().tolist()),
                index=0,
            )
            log_scale = st.toggle(
                "Log scale (cases, deaths, vaccination)",
                value=False,
                help="Log scale makes deaths and vaccination comparable on the same chart",
            )

        with st.expander("⚔️ Compare", expanded=False):
            country_list = sorted(kpi["country"].tolist())
            battle_c1 = st.selectbox("Country A", country_list,
                                     index=country_list.index("United States") if "United States" in country_list else 0)
            battle_c2 = st.selectbox("Country B", country_list,
                                     index=country_list.index("United Kingdom") if "United Kingdom" in country_list else 1)
            metric_options = {v: k for k, v in EXPLORABLE_METRICS.items()}
            leaderboard_metric_col = st.selectbox(
                "Leaderboard metric",
                list(EXPLORABLE_METRICS.values()),
                format_func=lambda c: EXPLORABLE_METRICS.get(c, c) if c in EXPLORABLE_METRICS.values()
                    else metric_options.get(c, c),
                index=list(EXPLORABLE_METRICS.values()).index("overall_resilience_index"),
            )
            leaderboard_metric_label = {v: k for k, v in EXPLORABLE_METRICS.items()}.get(leaderboard_metric_col, leaderboard_metric_col)

        with st.expander("🔭 Explore", expanded=False):
            metric_keys = list(EXPLORABLE_METRICS.keys())
            x_label = st.selectbox("X axis metric", metric_keys, index=0)
            y_label = st.selectbox("Y axis metric", metric_keys, index=3)

        st.divider()
        st.caption("Data: Our World in Data COVID-19 datasets")

    filtered_kpi     = filter_kpi(kpi, selected_continents)
    filtered_compact = compact if not selected_continents else compact[compact["continent"].isin(selected_continents)]

    # ── Hero ─────────────────────────────────────────────────────────────────
    st.markdown(
        '<div class="hero-title">COVID Insight Dashboard</div>'
        '<div class="hero-sub">'
        '<span class="hero-badge">INTERACTIVE</span>'
        'Explore pandemic dynamics, KPI indexes, vaccination trends, and country-level resilience.'
        '</div>',
        unsafe_allow_html=True,
    )
    build_hero_metrics(filtered_kpi)
    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabs ─────────────────────────────────────────────────────────────────
    tab_overview, tab_waves, tab_health, tab_vax, tab_country, tab_compare, tab_explore = st.tabs([
        "🌐 Overview",
        "📈 Pandemic Waves",
        "🏥 Healthcare & Mortality",
        "💉 Vaccinations",
        "🔍 Country Deep Dive",
        "⚔️ Compare",
        "🔭 Explore",
    ])

    # ── Tab 1: Overview ───────────────────────────────────────────────────────
    with tab_overview:
        st.plotly_chart(chart_global_waves(filtered_compact, selected_continents, log_scale), use_container_width=True)
        st.plotly_chart(chart_world_spread(filtered_compact, selected_continents), use_container_width=True)

    # ── Tab 2: Pandemic Waves ─────────────────────────────────────────────────
    with tab_waves:
        st.plotly_chart(chart_variant_waves(filtered_compact, selected_continents), use_container_width=True)
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(
                chart_testing_vs_positivity(compact, testing, selected_continents),
                use_container_width=True,
            )
        with c2:
            st.plotly_chart(
                chart_excess_mortality(excess, kpi, selected_continents),
                use_container_width=True,
            )

    # ── Tab 3: Healthcare & Mortality ─────────────────────────────────────────
    with tab_health:
        c3, c4 = st.columns(2)
        with c3:
            st.plotly_chart(chart_hospital_heatmap(hospital, selected_continents, kpi), use_container_width=True)
        with c4:
            st.plotly_chart(chart_kpi_scatter(filtered_kpi), use_container_width=True)
        st.plotly_chart(chart_continent_kpi_comparison(filtered_kpi), use_container_width=True)

    # ── Tab 4: Vaccinations ────────────────────────────────────────────────────
    with tab_vax:
        st.plotly_chart(chart_resilience_rank(filtered_kpi, top_n), use_container_width=True)
        c5, c6 = st.columns(2)
        with c5:
            st.plotly_chart(chart_vax_acceptance(yougov), use_container_width=True)
        with c6:
            st.plotly_chart(chart_us_states(us), use_container_width=True)
        st.plotly_chart(chart_manufacturer_mix(mfr, manufacturer_country), use_container_width=True)

    # ── Tab 5: Country Deep Dive ──────────────────────────────────────────────
    with tab_country:
        st.subheader(f"Deep Dive: {selected_country}")
        c7, c8 = st.columns([3, 2])
        with c7:
            st.plotly_chart(chart_country_trends(compact, selected_country, log_scale), use_container_width=True)
        with c8:
            st.plotly_chart(chart_country_radar(kpi, selected_country), use_container_width=True)

        # ── Policy vs R timeline ──────────────────────────────────────────────
        st.markdown("#### Policy Stringency vs Reproduction Rate Timeline")
        st.caption(
            "Top panel: R value (red line) and overall stringency index (blue area). "
            "R > 1 means the outbreak is growing. Bottom panel: intensity of each individual policy measure."
        )
        policy_data = load_policy_data()
        st.plotly_chart(
            chart_policy_r_timeline(compact, policy_data, selected_country),
            use_container_width=True,
        )

        country_row = filtered_kpi[filtered_kpi["country"] == selected_country]
        if country_row.empty:
            country_row = kpi[kpi["country"] == selected_country]

        if not country_row.empty:
            st.markdown("#### KPI Index Breakdown")
            display_cols = ["country", "continent", "overall_resilience_index"] + KPI_COLS
            existing_cols = [c for c in display_cols if c in country_row.columns]
            st.dataframe(
                country_row[existing_cols].round(2),
                use_container_width=True,
                hide_index=True,
            )

        st.divider()
        st.markdown("#### Full KPI Table — Filtered Countries")
        with st.expander("Show / hide full KPI table", expanded=False):
            show_cols = ["country", "continent", "overall_resilience_index",
                         "vaccination_protection_index", "mortality_burden_index",
                         "transmission_risk_index", "response_strength_index",
                         "health_system_stress_index", "vaccine_acceptance_index"]
            existing = [c for c in show_cols if c in filtered_kpi.columns]
            st.dataframe(filtered_kpi[existing].round(2), use_container_width=True, hide_index=True)

    # ── Tab 6: Compare ────────────────────────────────────────────────────────
    with tab_compare:
        st.subheader(f"⚔️  {battle_c1}  vs  {battle_c2}")
        st.caption("Winner per metric shown below. For risk/burden indexes, lower score wins.")
        build_battle_scoreboard(kpi, battle_c1, battle_c2)
        st.markdown("<br>", unsafe_allow_html=True)
        st.plotly_chart(chart_country_battle(kpi, battle_c1, battle_c2), use_container_width=True)

        st.divider()
        st.subheader("🏆 Pandemic Leaderboard")
        st.plotly_chart(
            chart_leaderboard(filtered_kpi, leaderboard_metric_col, leaderboard_metric_label, top_n),
            use_container_width=True,
        )

    # ── Tab 7: Explore ────────────────────────────────────────────────────────
    with tab_explore:
        st.subheader("🏎️  Vaccination Race")
        st.caption("Watch countries race to the highest vaccination rate. Press ▶ Play.")
        race_frames = build_vax_race_frames(compact, n=15)
        st.plotly_chart(chart_vaccination_race(race_frames, n=15), use_container_width=True)

        st.divider()
        st.subheader("🔬 Policy Effectiveness")
        st.caption(
            "For each country: measures the average R value in the 3 weeks "
            "before vs after the first time stringency index hit 60. "
            "Positive bar = R fell after restrictions tightened."
        )
        policy_data_explore = load_policy_data()
        eff_df = compute_policy_effectiveness(compact, policy_data_explore)
        st.plotly_chart(chart_policy_effectiveness(eff_df, n=25), use_container_width=True)

        st.divider()
        c_corr, c_atlas = st.columns(2)
        with c_corr:
            st.subheader("📊 Correlation Explorer")
            x_col = EXPLORABLE_METRICS[x_label]
            y_col = EXPLORABLE_METRICS[y_label]
            st.plotly_chart(
                chart_correlation_explorer(kpi, x_col, y_col, x_label, y_label),
                use_container_width=True,
            )
        with c_atlas:
            st.subheader("🌍 Resilience Atlas")
            st.plotly_chart(chart_resilience_atlas(kpi, compact), use_container_width=True)

        st.divider()
        st.subheader("🗺️  COVID Arrival Map")
        st.caption("First date each country reached 1 case per million population. Earlier = darker red.")
        arrival_df = compute_arrival_map(compact)
        st.plotly_chart(chart_covid_arrival_map(arrival_df), use_container_width=True)


if __name__ == "__main__":
    render_dashboard()
