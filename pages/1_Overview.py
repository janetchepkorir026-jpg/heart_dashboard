"""Page 1: Dataset overview."""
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

configure_page("Overview")

try:
    df = load_data()
except Exception as exc:
    st.error(f"Unable to load the bundled dataset: {exc}")
    st.stop()

add_sidebar_info(df)
page_header(
    "❤️ Framingham Heart Study Dashboard",
    "Page 1 of 3 · Overview of participant characteristics and the study dataset.",
)
st.info(
    "The dashboard loads `data/fhs.csv` automatically. No forms, uploads, or manual data entry are required. "
    "Use the page navigation in the sidebar to explore the other sections.",
    icon="ℹ️",
)

n = len(df)
mean_age = df["age1"].mean()
mean_bmi = df["bmi1"].mean() if "bmi1" in df.columns else float("nan")
mean_chol = df["totchol1"].mean() if "totchol1" in df.columns else float("nan")
chd_pct = yes_percent(df["anychd"]) if "anychd" in df.columns else float("nan")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Participants", f"{n:,}")
k2.metric("Average baseline age", f"{mean_age:.1f} years" if mean_age == mean_age else "N/A")
k3.metric("Average baseline BMI", f"{mean_bmi:.1f}" if mean_bmi == mean_bmi else "N/A")
k4.metric("Any CHD recorded", f"{chd_pct:.1f}%" if chd_pct == chd_pct else "N/A")

left, right = st.columns(2)
with left:
    st.subheader("Baseline age distribution")
    age_data = df.dropna(subset=["age1"])
    fig = px.histogram(
        age_data,
        x="age1",
        color="sex1",
        nbins=24,
        barmode="overlay",
        opacity=0.78,
        labels={"age1": "Age at first examination (years)", "count": "Participants", "sex1": "Sex"},
    )
    fig.update_yaxes(title="Participants")
    st.plotly_chart(style_figure(fig), use_container_width=True)

with right:
    st.subheader("Participants by sex")
    sex_counts = (
        df["sex1"].fillna("Unknown").astype(str).value_counts()
        .rename_axis("Sex").reset_index(name="Participants")
    )
    fig = px.bar(sex_counts, x="Sex", y="Participants", text="Participants", labels={"Sex": "Sex"})
    fig.update_traces(textposition="outside")
    st.plotly_chart(style_figure(fig), use_container_width=True)

st.subheader("Baseline health measurements")
measurement_specs = [
    ("bmi1", "BMI", "Body mass index"),
    ("sysbp1", "Systolic blood pressure", "mmHg"),
    ("diabp1", "Diastolic blood pressure", "mmHg"),
    ("totchol1", "Total cholesterol", "mg/dL"),
]
cols = st.columns(4)
for col, (field, label, unit) in zip(cols, measurement_specs):
    if field in df.columns and df[field].notna().any():
        col.metric(label, f"{df[field].mean():.1f} {unit}")
    else:
        col.metric(label, "Not available")

st.subheader("Dataset snapshot")
summary = {
    "Measure": ["Rows (participants)", "Columns (variables)", "Missing cells", "Complete cells"],
    "Value": [f"{df.shape[0]:,}", f"{df.shape[1]:,}", f"{int(df.isna().sum().sum()):,}", f"{int(df.notna().sum().sum()):,}"],
}
st.dataframe(summary, hide_index=True, use_container_width=True)
add_data_note()
