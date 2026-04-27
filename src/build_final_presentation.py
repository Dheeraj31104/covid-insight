from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

CURRENT_DIR = Path(__file__).resolve().parent
BASE_DIR = CURRENT_DIR.parent
VENDOR_DIR = BASE_DIR / ".vendor"
if str(VENDOR_DIR) not in sys.path:
    sys.path.insert(0, str(VENDOR_DIR))

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


OUTPUT_PPT = BASE_DIR / "output" / "COVID_Insight_Final_Presentation.pptx"
PROPOSAL_PPT = Path("/Users/dheerajkaranam/Downloads/DATA_VIZ_Final_Proposal (1).pptx")
FIG_DIR = BASE_DIR / "output" / "figures"
DATA_DIR = BASE_DIR / "output" / "data"

NAVY = RGBColor(23, 32, 51)
SLATE = RGBColor(71, 85, 105)
TEAL = RGBColor(15, 118, 110)
WARM = RGBColor(217, 119, 6)
LIGHT_BG = RGBColor(247, 244, 234)
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(225, 220, 205)
RED = RGBColor(185, 28, 28)


def set_background(slide, color=LIGHT_BG) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_title(slide, title: str, subtitle: str | None = None) -> None:
    box = slide.shapes.add_textbox(Inches(0.7), Inches(0.4), Inches(11.4), Inches(0.8))
    tf = box.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.size = Pt(28)
    run.font.bold = True
    run.font.color.rgb = NAVY
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(12)
        p2.font.color.rgb = SLATE


def add_bullets(slide, items: list[str], left: float, top: float, width: float, height: float, font_size: int = 18) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(font_size)
        p.font.color.rgb = NAVY
        p.level = 0
        p.space_after = Pt(8)


def add_image(slide, image_path: Path, left: float, top: float, width: float, height: float | None = None) -> None:
    if image_path.exists():
        if height is None:
            slide.shapes.add_picture(str(image_path), Inches(left), Inches(top), width=Inches(width))
        else:
            slide.shapes.add_picture(str(image_path), Inches(left), Inches(top), width=Inches(width), height=Inches(height))


def add_stat_card(slide, title: str, value: str, left: float, top: float, color: RGBColor) -> None:
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(2.55), Inches(1.2))
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = BORDER

    title_box = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.12), Inches(2.2), Inches(0.35))
    p1 = title_box.text_frame.paragraphs[0]
    p1.text = title
    p1.font.size = Pt(11)
    p1.font.color.rgb = SLATE

    value_box = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.42), Inches(2.1), Inches(0.5))
    p2 = value_box.text_frame.paragraphs[0]
    p2.text = value
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = color


def add_footer(slide, text: str) -> None:
    box = slide.shapes.add_textbox(Inches(0.7), Inches(7.0), Inches(11.2), Inches(0.3))
    p = box.text_frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(10)
    p.font.color.rgb = SLATE
    p.alignment = PP_ALIGN.RIGHT


def build_deck() -> Path:
    proposal = Presentation(str(PROPOSAL_PPT))
    prs = Presentation()
    prs.slide_width = proposal.slide_width
    prs.slide_height = proposal.slide_height
    blank = prs.slide_layouts[6]

    kpi = pd.read_csv(DATA_DIR / "country_kpi_indexes.csv")
    quality = pd.read_csv(DATA_DIR / "data_quality_summary.csv")

    top_res = ", ".join(kpi["country"].head(5).tolist())
    bottom_res = ", ".join(kpi["country"].tail(5).tolist())
    top_mort = ", ".join(kpi.sort_values("mortality_burden_index", ascending=False)["country"].head(5).tolist())
    top_vax = ", ".join(kpi.sort_values("vaccination_protection_index", ascending=False)["country"].head(5).tolist())
    missing = ", ".join(quality["column"].head(5).tolist())

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "COVID Insight Dashboard and Final Analysis", "Data Visualization Project | Built from multi-source COVID datasets")
    add_bullets(
        slide,
        [
            "Project focus: cleaning, exploratory analysis, KPI construction, and insight visualization.",
            "Datasets used: cases, deaths, policy, testing, hospital burden, vaccinations, excess mortality, and survey sentiment.",
            "Final deliverables: interactive dashboard, KPI index table, 11+ visuals, and presentation-ready narrative.",
        ],
        0.8,
        1.5,
        6.2,
        2.0,
    )
    add_image(slide, FIG_DIR / "11_resilience_index.png", 7.0, 1.2, 4.7)
    add_footer(slide, "Prepared from local project outputs and KPI calculations")

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "Problem Statement and Motivation")
    add_bullets(
        slide,
        [
            "COVID-19 is a multi-dimensional crisis spanning epidemiology, mobility, hospital pressure, vaccination, and public behavior.",
            "A single chart cannot explain pandemic dynamics; we need integrated views across time, geography, and response systems.",
            "Goal: transform raw multi-source CSV files into an interpretable dashboard and KPI framework for insight-driven storytelling.",
        ],
        0.8,
        1.3,
        10.8,
        2.4,
    )
    add_image(slide, FIG_DIR / "01_cases_by_continent.png", 0.8, 3.3, 5.2)
    add_image(slide, FIG_DIR / "03_stringency_vs_r.png", 6.2, 3.3, 5.2)
    add_footer(slide, "Motivation: connect case waves with policy and response behavior")

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "Dataset Overview")
    add_bullets(
        slide,
        [
            "Core integrated dataset: 565k+ rows across 262 entities and dates from January 2020 to February 2026.",
            "Supporting datasets: hospital occupancy, testing, vaccination by country and state, manufacturer mix, excess mortality, YouGov sentiment.",
            "Project scope retained real countries and removed aggregate OWID entities for country-level comparison.",
        ],
        0.8,
        1.25,
        10.9,
        2.0,
    )
    add_stat_card(slide, "Countries in KPI table", f"{kpi['country'].nunique()}", 0.9, 3.1, TEAL)
    add_stat_card(slide, "Avg Resilience", f"{kpi['overall_resilience_index'].mean():.1f}", 3.7, 3.1, WARM)
    add_stat_card(slide, "Avg Vax Protection", f"{kpi['vaccination_protection_index'].mean():.1f}", 6.5, 3.1, TEAL)
    add_stat_card(slide, "Avg Mortality Burden", f"{kpi['mortality_burden_index'].mean():.1f}", 9.3, 3.1, RED)
    add_image(slide, FIG_DIR / "02_data_missingness.png", 1.1, 4.6, 9.7)
    add_footer(slide, f"Highest missingness fields in integrated table: {missing}")

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "Phase 1: Data Cleaning")
    add_bullets(
        slide,
        [
            "Standardized all date fields, converted numeric measures, and aligned country-level joins.",
            "Removed aggregate records, retained real-country observations, and merged latest non-null indicators per KPI field.",
            "Data quality audit showed gaps concentrated in hospital/ICU and booster coverage fields rather than core case/death measures.",
        ],
        0.8,
        1.3,
        5.0,
        2.8,
    )
    add_image(slide, FIG_DIR / "02_data_missingness.png", 6.0, 1.5, 5.3)
    add_footer(slide, "Cleaning was necessary to make cross-dataset comparisons reliable")

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "Phase 2: Exploratory Data Analysis")
    add_image(slide, FIG_DIR / "01_cases_by_continent.png", 0.7, 1.4, 5.4)
    add_image(slide, FIG_DIR / "05_testing_vs_positivity.png", 6.1, 1.4, 5.3)
    add_bullets(
        slide,
        [
            "Continents experienced different wave timing and peak magnitudes.",
            "High positivity with low testing intensity suggests surveillance gaps.",
            "Case waves were not synchronized globally, reinforcing the need for regional analysis.",
        ],
        0.9,
        5.9,
        10.3,
        1.0,
        font_size=16,
    )

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "KPI Indexes: Why We Built Them")
    add_bullets(
        slide,
        [
            "COVID metrics come in different units: cases per million, positivity, hospital occupancy, vaccination per hundred, and policy scores.",
            "Direct comparison is difficult, so we normalized each metric to a common 0-100 scale using Min-Max normalization.",
            "This allows us to combine multiple indicators into interpretable indexes for cross-country comparison and dashboard storytelling.",
            "KPI indexes make the project analytical, not just descriptive, by summarizing outbreak pressure, response, protection, and resilience.",
        ],
        0.8,
        1.35,
        6.0,
        3.0,
        font_size=17,
    )
    add_bullets(
        slide,
        [
            "Normalization Formula",
            "MinMax(Xi) = 100 * (Xi - min(X)) / (max(X) - min(X))",
        ],
        0.95,
        4.8,
        5.5,
        0.9,
        font_size=18,
    )
    add_image(slide, FIG_DIR / "11_resilience_index.png", 6.5, 1.5, 4.8)
    add_footer(slide, "Normalized KPI indexes let different COVID measures be combined fairly")

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "KPI Indexes: Formulas and Meaning")
    add_bullets(
        slide,
        [
            "Transmission Risk = 0.5 Cases + 0.3 Reproduction Rate + 0.2 Positivity",
            "Health System Stress = 0.45 Hospital Occupancy + 0.35 ICU Occupancy + 0.2 Death Pressure",
            "Vaccination Protection = 0.4 Vaccinated + 0.4 Fully Vaccinated + 0.2 Boosters",
            "Response Strength = 0.6 Stringency + 0.4 Testing Intensity",
            "Mortality Burden = 0.6 Reported Deaths + 0.4 Excess Mortality",
            "Vaccine Acceptance = 0.6 Willingness + 0.4 (100 - Unwillingness)",
            "Overall Resilience = 0.35 Protection + 0.20 Response + 0.15 Acceptance - 0.15 Transmission - 0.15 Stress",
        ],
        0.75,
        1.35,
        10.8,
        3.9,
        font_size=15,
    )
    add_bullets(
        slide,
        [
            "Importance: these indexes reveal which countries were more resilient, which faced higher mortality burden, and how vaccination and response shaped outcomes.",
        ],
        0.9,
        5.9,
        10.2,
        0.7,
        font_size=17,
    )
    add_footer(slide, "Weighted formulas combine multiple dimensions of pandemic performance")

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "Calculated KPI Highlights")
    add_bullets(
        slide,
        [
            f"Highest overall resilience: {top_res}",
            f"Lowest overall resilience: {bottom_res}",
            f"Highest mortality burden: {top_mort}",
            f"Strongest vaccination protection: {top_vax}",
        ],
        0.8,
        1.3,
        10.8,
        2.0,
        font_size=18,
    )
    add_stat_card(slide, "Top Country", kpi.iloc[0]["country"], 0.9, 3.2, TEAL)
    add_stat_card(slide, "Top Resilience Score", f"{kpi.iloc[0]['overall_resilience_index']:.1f}", 3.7, 3.2, TEAL)
    add_stat_card(slide, "Highest Mortality Burden", kpi.sort_values('mortality_burden_index', ascending=False).iloc[0]["country"], 6.5, 3.2, RED)
    add_stat_card(slide, "Mortality Score", f"{kpi['mortality_burden_index'].max():.1f}", 9.3, 3.2, RED)
    add_image(slide, FIG_DIR / "04_vaccination_vs_deaths.png", 1.0, 4.7, 10.0)

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "Meaningful Insight Plots")
    add_image(slide, FIG_DIR / "03_stringency_vs_r.png", 0.7, 1.3, 5.2)
    add_image(slide, FIG_DIR / "07_excess_vs_reported.png", 6.0, 1.3, 5.2)
    add_bullets(
        slide,
        [
            "Stringency and reproduction rate are related, but effects are lagged and uneven across countries.",
            "Excess mortality helps expose burden beyond officially reported COVID deaths.",
        ],
        0.8,
        5.9,
        10.6,
        0.8,
        font_size=16,
    )

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "Healthcare and Vaccination Insights")
    add_image(slide, FIG_DIR / "06_hospital_heatmap.png", 0.7, 1.3, 5.3)
    add_image(slide, FIG_DIR / "09_us_vaccination_extremes.png", 6.0, 1.3, 5.3)
    add_bullets(
        slide,
        [
            "Hospital burden remained concentrated in a smaller set of countries during recent high-pressure periods.",
            "US states still show strong variation in final vaccination coverage, highlighting persistent geographic inequality.",
        ],
        0.9,
        5.9,
        10.5,
        0.8,
        font_size=16,
    )

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "Public Sentiment and Vaccine Supply")
    add_image(slide, FIG_DIR / "08_vaccine_acceptance.png", 0.7, 1.3, 5.2)
    add_image(slide, FIG_DIR / "10_manufacturer_mix.png", 6.0, 1.3, 5.2)
    add_bullets(
        slide,
        [
            "Public willingness to vaccinate differs significantly across countries and influences long-run protection.",
            "Manufacturer mix changed over time, reflecting supply chains, policy choices, and regional rollout strategies.",
        ],
        0.8,
        5.9,
        10.5,
        0.8,
        font_size=16,
    )

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "Interactive Dashboard Deliverable")
    add_bullets(
        slide,
        [
            "Built an interactive Streamlit dashboard with continent filters, country drill-down, KPI tables, animated world spread, and wave interpretation views.",
            "The dashboard translates the static analysis into a webpage-style exploration tool for class presentation and live demo.",
        ],
        0.8,
        1.3,
        10.7,
        1.6,
    )
    add_bullets(
        slide,
        [
            "Key interaction modules:",
            "Global wave timeline",
            "Animated world spread map",
            "KPI scatter and resilience ranking",
            "Country trend drill-down",
            "Testing, hospital, sentiment, and manufacturer views",
        ],
        1.0,
        3.0,
        4.0,
        2.6,
        font_size=16,
    )
    add_image(slide, FIG_DIR / "11_resilience_index.png", 5.6, 2.2, 5.4)
    add_footer(slide, "Interactive app file: src/dashboard_app.py")

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "Final Conclusions")
    add_bullets(
        slide,
        [
            "Pandemic outcomes depend on multiple linked systems: transmission, healthcare stress, policy response, vaccination, and social acceptance.",
            "The KPI framework adds original analytical value beyond descriptive charts and helps rank country resilience in a compact way.",
            "The combination of static figures and interactive dashboard supports both storytelling and exploration.",
        ],
        0.9,
        1.6,
        10.4,
        2.4,
    )
    add_bullets(
        slide,
        [
            "Takeaway: COVID analysis is strongest when data cleaning, multi-source integration, KPI design, and visual narrative are treated as one pipeline.",
        ],
        0.9,
        4.6,
        10.2,
        0.8,
        font_size=18,
    )
    add_footer(slide, "Final deck generated from project datasets and computed indexes")

    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_title(slide, "Thank You")
    add_bullets(
        slide,
        [
            "Questions?",
            "Project assets: dashboard, KPI table, report, and figures are all included in the project workspace.",
        ],
        3.0,
        2.5,
        6.0,
        1.6,
        font_size=24,
    )

    prs.save(str(OUTPUT_PPT))
    return OUTPUT_PPT


if __name__ == "__main__":
    path = build_deck()
    print(path)
