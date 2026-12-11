"""Page 3: Cardiovascular outcomes, follow-up time, and data completeness."""
import pandas as pd
import plotly.express as px
import streamlit as st

from utils import (
    add_data_note,
    add_sidebar_info,
    configure_page,
    load_data,
    outcome_summary,
    page_header,
    style_figure,
    yes_count,
    yes_percent,
)

configure_page("Outcomes and Trends")
try:
    df = load_data()
except Exception as exc:
    st.error(f"Unable to load the bundled dataset: {exc}")
    st.stop()

add_sidebar_info(df)
page_header(
    "Cardiovascular Outcomes and Follow-up",
    "Page 3 of 3 · Summaries of recorded outcomes, differences by sex, follow-up time, and data completeness.",
)

outcome_cols = ["anychd", "cvd", "stroke", "death", "angina", "hospmi", "mi_fchd", "hyperten"]
summary_df = outcome_summary(df, outcome_cols)

if not summary_df.empty:
    featured = summary_df[summary_df["Column"].isin(["anychd", "cvd", "stroke", "death"])]
    cards = st.columns(4)
    featured_lookup = {row["Column"]: row for _, row in featured.iterrows()}
    labels = [
        ("anychd", "Any CHD recorded"),
        ("cvd", "CVD recorded"),
        ("stroke", "Stroke recorded"),
        ("death", "Death recorded"),
    ]
    for card, (key, label) in zip(cards, labels):
        if key in featured_lookup:
            value = featured_lookup[key]["Percentage recorded Yes"]
            card.metric(label, f"{value:.1f}%" if pd.notna(value) else "N/A")
        else:
            card.metric(label, "Not available")

    st.subheader("Recorded outcomes during follow-up")
    chart_df = summary_df.dropna(subset=["Percentage recorded Yes"]).sort_values("Percentage recorded Yes")
    fig = px.bar(
        chart_df,
        x="Percentage recorded Yes",
        y="Outcome",
        orientation="h",
        text=chart_df["Percentage recorded Yes"].map(lambda value: f"{value:.1f}%"),
        hover_data={"Events recorded": True, "Valid records": True, "Percentage recorded Yes": ":.1f"},
        labels={"Percentage recorded Yes": "Records marked Yes (%)"},
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    st.plotly_chart(style_figure(fig, height=430), use_container_width=True)

    st.subheader("Outcome summary table")
    display_df = summary_df[["Outcome", "Events recorded", "Valid records", "Percentage recorded Yes"]].copy()
    display_df["Percentage recorded Yes"] = display_df["Percentage recorded Yes"].round(1)
    st.dataframe(display_df, hide_index=True, use_container_width=True)
else:
    st.warning("The expected cardiovascular outcome variables were not found in the dataset.")

st.subheader("Recorded outcomes by sex")
sex_rows = []
if "sex1" in df.columns:
    compare_outcomes = [column for column in ["anychd", "cvd", "stroke", "death"] if column in df.columns]
    for sex, group in df.groupby("sex1", dropna=False):
        for field in compare_outcomes:
            sex_rows.append(
                {
                    "Sex": str(sex) if pd.notna(sex) else "Unknown",
                    "Outcome": field.upper(),
                    "Percentage recorded Yes": yes_percent(group[field]),
                    "Events recorded": yes_count(group[field]),
                }
            )
sex_df = pd.DataFrame(sex_rows).dropna(subset=["Percentage recorded Yes"])
if not sex_df.empty:
    fig = px.bar(
        sex_df,
        x="Outcome",
        y="Percentage recorded Yes",
        color="Sex",
        barmode="group",
        text_auto=".1f",
        labels={"Percentage recorded Yes": "Records marked Yes (%)"},
    )
    st.plotly_chart(style_figure(fig, height=380), use_container_width=True)

st.subheader("Follow-up time recorded in the dataset")
time_specs = [
    ("timechd", "Time to CHD (years)"),
    ("timecvd", "Time to CVD (years)"),
    ("timestrk", "Time to stroke (years)"),
    ("timedth", "Time to death (years)"),
]
time_cols = st.columns(2)
for index, (field, label) in enumerate(time_specs):
    if field not in df.columns or df[field].notna().sum() == 0:
        continue
    with time_cols[index % 2]:
        plot_data = df[[field]].dropna()
        fig = px.histogram(plot_data, x=field, nbins=28, labels={field: label}, title=label)
        fig.update_yaxes(title="Participants")
        st.plotly_chart(style_figure(fig, height=310), use_container_width=True)

st.caption(
    "Follow-up-time variables are shown as stored in the source file. The dashboard does not fit a survival model "
    "or reinterpret censoring; a value at the end of follow-up may represent censoring rather than an event."
)

st.subheader("Data completeness")
missing = (df.isna().mean() * 100).sort_values(ascending=False).head(15).reset_index()
missing.columns = ["Variable", "Missing (%)"]
fig = px.bar(
    missing.sort_values("Missing (%)"),
    x="Missing (%)",
    y="Variable",
    orientation="h",
    labels={"Missing (%)": "Missing values (%)"},
)
st.plotly_chart(style_figure(fig, height=430), use_container_width=True)

add_data_note()
