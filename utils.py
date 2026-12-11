"""Shared utilities for the Framingham Heart Study Streamlit dashboard."""
from __future__ import annotations

from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
DATA_PATHS = (BASE_DIR / "data" / "fhs.csv", BASE_DIR / "fhs.csv")


@st.cache_data(show_spinner="Loading the Framingham dataset...")
def load_data() -> pd.DataFrame:
    """Load the bundled CSV automatically. No user upload or data entry is needed."""
    data_path = next((path for path in DATA_PATHS if path.is_file()), None)
    if data_path is None:
        searched = " and ".join(str(path.relative_to(BASE_DIR)) for path in DATA_PATHS)
        raise FileNotFoundError(
            f"The dataset file was not found. Expected fhs.csv in: {searched}. "
            "Keep the data folder in the same GitHub repository as app.py."
        )

    frame = pd.read_csv(data_path, low_memory=False)
    if frame.empty:
        raise ValueError("The bundled fhs.csv file contains no records.")

    # Convert common measurement and follow-up columns to numeric values safely.
    numeric_prefixes = (
        "age", "bmi", "sysbp", "diabp", "totchol", "glucose", "heartrte",
        "cigpday", "time", "hdlc", "ldlc", "bmidiff",
    )
    for column in frame.columns:
        if column.lower().startswith(numeric_prefixes):
            frame[column] = pd.to_numeric(frame[column], errors="coerce")

    required = {"age1", "sex1"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(
            "This does not look like the expected Framingham dataset. "
            f"Missing required column(s): {', '.join(sorted(missing))}."
        )
    return frame


def configure_page(title: str) -> None:
    """Apply consistent page settings and styling."""
    # Global page configuration is set once in app.py. This function adds
    # consistent visual styling to whichever named page is currently active.
    st.markdown(
        """
        <style>
          .block-container {padding-top: 1.7rem; padding-bottom: 2.5rem;}
          .main-title {font-size: 2.05rem; font-weight: 760; margin-bottom: .15rem;}
          .sub-title {color: #64748b; margin-top: 0; margin-bottom: 1.15rem;}
          div[data-testid="stMetric"] {
            background: rgba(128,128,128,.065);
            border: 1px solid rgba(128,128,128,.16);
            padding: 12px 15px;
            border-radius: 12px;
          }
          .section-note {font-size: .88rem; color: #64748b;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str) -> None:
    st.markdown(f'<p class="main-title">{title}</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="sub-title">{subtitle}</p>', unsafe_allow_html=True)


def add_sidebar_info(df: pd.DataFrame) -> None:
    """Show static project information; deliberately no data-entry widgets."""
    with st.sidebar:
        st.markdown("## ❤️ Framingham Dashboard")
        st.caption("Three-page exploratory health-data dashboard")
        st.divider()
        st.markdown(f"**Dataset:** `fhs.csv`  ")
        st.markdown(f"**Participants:** {len(df):,}  ")
        st.markdown(f"**Variables:** {df.shape[1]:,}")
        st.divider()
        st.caption("Use the page links above to navigate between Overview, Risk Factors, and Outcomes & Trends.")


def yes_no_values(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip().str.lower()


def yes_count(series: pd.Series) -> int:
    return int((yes_no_values(series) == "yes").sum())


def yes_percent(series: pd.Series) -> float:
    values = yes_no_values(series)
    valid = values.isin(["yes", "no"])
    if not valid.any():
        return float("nan")
    return float((values[valid] == "yes").mean() * 100)


def outcome_summary(frame: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    labels = {
        "anychd": "Any coronary heart disease (CHD)",
        "cvd": "Cardiovascular disease (CVD)",
        "stroke": "Stroke",
        "death": "Death",
        "angina": "Angina",
        "hospmi": "Hospitalised myocardial infarction",
        "mi_fchd": "Myocardial infarction / fatal CHD",
        "hyperten": "Hypertension",
    }
    rows: list[dict[str, object]] = []
    for column in columns:
        if column in frame.columns:
            rows.append(
                {
                    "Outcome": labels.get(column, column.replace("_", " ").title()),
                    "Events recorded": yes_count(frame[column]),
                    "Valid records": int(yes_no_values(frame[column]).isin(["yes", "no"]).sum()),
                    "Percentage recorded Yes": yes_percent(frame[column]),
                    "Column": column,
                }
            )
    return pd.DataFrame(rows)


def style_figure(fig, height: int = 360):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=12, r=12, t=45, b=12),
        legend_title_text="",
        title_x=0.02,
        font=dict(family="Arial, sans-serif", size=13),
    )
    return fig


def available_columns(frame: pd.DataFrame, columns: Iterable[str]) -> list[str]:
    return [column for column in columns if column in frame.columns]


def add_data_note() -> None:
    st.caption(
        "Source: the bundled Framingham Heart Study CSV. Results are descriptive summaries of this dataset, "
        "not medical advice or an individual diagnosis."
    )
