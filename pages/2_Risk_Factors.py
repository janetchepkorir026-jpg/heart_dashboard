"""Page 2: Baseline risk factors and repeated examination measurements."""
import pandas as pd
import plotly.express as px
import streamlit as st

from utils import (
    add_data_note,
    add_sidebar_info,
    configure_page,
    load_data,
    page_header,
    style_figure,
    yes_percent,
)

configure_page("Risk Factors")
try:
    df = load_data()
except Exception as exc:
    st.error(f"Unable to load the bundled dataset: {exc}")
    st.stop()

add_sidebar_info(df)
page_header(
    "Risk Factors and Health Measurements",
    "Page 2 of 3 · Explore smoking, diabetes, BMI, blood pressure, cholesterol, and changes across examinations.",
)

# Baseline risk-factor indicators
risk_specs = [
    ("cursmoke1", "Current smokers"),
    ("diabetes1", "Participants with diabetes"),
    ("bpmeds1", "Taking blood-pressure medication"),
]
metric_cols = st.columns(3)
for col, (field, label) in zip(metric_cols, risk_specs):
    if field in df.columns:
        pct = yes_percent(df[field])
        col.metric(label, f"{pct:.1f}%" if pct == pct else "N/A")
    else:
        col.metric(label, "Not available")

st.subheader("Baseline risk-factor distributions")
plots = [
    ("bmi1", "Body mass index", "BMI"),
    ("sysbp1", "Systolic blood pressure", "mmHg"),
    ("diabp1", "Diastolic blood pressure", "mmHg"),
    ("totchol1", "Total cholesterol", "mg/dL"),
    ("glucose1", "Blood glucose", "mg/dL"),
    ("cigpday1", "Cigarettes smoked per day", "Cigarettes/day"),
]
plot_cols = st.columns(2)
for index, (field, title, x_title) in enumerate(plots):
    if field not in df.columns or df[field].notna().sum() == 0:
        continue
    with plot_cols[index % 2]:
        fig = px.histogram(
            df.dropna(subset=[field]),
            x=field,
            color="sex1" if "sex1" in df.columns else None,
            nbins=28,
            labels={field: x_title, "sex1": "Sex"},
            title=title,
        )
        fig.update_yaxes(title="Participants")
        st.plotly_chart(style_figure(fig, height=330), use_container_width=True)

st.subheader("How average measurements change across examinations")
visit_fields = {
    "BMI": ["bmi1", "bmi2", "bmi3"],
    "Systolic blood pressure": ["sysbp1", "sysbp2", "sysbp3"],
    "Diastolic blood pressure": ["diabp1", "diabp2", "diabp3"],
    "Total cholesterol": ["totchol1", "totchol2", "totchol3"],
    "Blood glucose": ["glucose1", "glucose2", "glucose3"],
}
visit_rows = []
for measure, columns in visit_fields.items():
    for visit_number, field in enumerate(columns, start=1):
        if field in df.columns:
            values = pd.to_numeric(df[field], errors="coerce")
            if values.notna().any():
                visit_rows.append(
                    {
                        "Measurement": measure,
                        "Examination": f"Examination {visit_number}",
                        "Mean value": values.mean(),
                        "Records available": int(values.notna().sum()),
                    }
                )

visit_df = pd.DataFrame(visit_rows)
if not visit_df.empty:
    # Separate scales are important: each measurement gets its own panel.
    fig = px.line(
        visit_df,
        x="Examination",
        y="Mean value",
        color="Measurement",
        markers=True,
        facet_col="Measurement",
        facet_col_wrap=2,
        hover_data=["Records available"],
    )
    fig.update_yaxes(matches=None)
    fig.for_each_annotation(lambda annotation: annotation.update(text=annotation.text.split("=")[-1]))
    st.plotly_chart(style_figure(fig, height=650), use_container_width=True)
else:
    st.info("Repeated examination measurements are not available in this version of the dataset.")

st.subheader("Risk-factor profile by sex")
profile_rows = []
for field, label in [("cursmoke1", "Current smoking"), ("diabetes1", "Diabetes"), ("bpmeds1", "Blood-pressure medication")]:
    if field not in df.columns or "sex1" not in df.columns:
        continue
    for sex, group in df.groupby("sex1", dropna=False):
        pct = yes_percent(group[field])
        profile_rows.append({"Risk factor": label, "Sex": str(sex) if pd.notna(sex) else "Unknown", "Percentage recorded Yes": pct})
profile_df = pd.DataFrame(profile_rows).dropna(subset=["Percentage recorded Yes"])
if not profile_df.empty:
    fig = px.bar(
        profile_df,
        x="Risk factor",
        y="Percentage recorded Yes",
        color="Sex",
        barmode="group",
        labels={"Percentage recorded Yes": "Participants (%)"},
        text_auto=".1f",
    )
    st.plotly_chart(style_figure(fig, height=380), use_container_width=True)

add_data_note()
