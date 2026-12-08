
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Data Quality Incident Investigator",
    page_icon="🔍",
    layout="wide",
)

REPORT_PATH = (
    Path(__file__).resolve().parent
    / "reports"
    / "ai_investigated_incident_report.json"
)


# --------------------------------------------------
# LOAD INVESTIGATION REPORT
# --------------------------------------------------

@st.cache_data
def load_report():
    if not REPORT_PATH.exists():
        raise FileNotFoundError(
            f"Investigation report not found: {REPORT_PATH}"
        )

    with open(REPORT_PATH, encoding="utf-8") as file:
        return json.load(file)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🔍 Data Quality Incident Investigator")

st.markdown(
    """
    **AI-Assisted Data Quality Monitoring and Root Cause Analysis**

    Monitor data quality, identify incidents, understand root causes,
    and review recommended corrective actions.
    """
)

st.divider()


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

try:
    report = load_report()
except (FileNotFoundError, json.JSONDecodeError) as error:
    st.error(str(error))
    st.info(
        "Generate the investigation report before starting the dashboard."
    )
    st.stop()


incidents = report.get("incidents", [])
incident_df = pd.DataFrame(incidents)

total_records = report.get("total_records", 0)
affected_records = report.get("affected_records", 0)
total_incidents = report.get("total_incidents", 0)
quality_score = report.get("overall_quality_score", 0)

severity_summary = report.get("severity_summary", {})
dataset_results = report.get("dataset_results", {})
rule_summary = report.get("rule_summary", {})


# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.subheader("Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", f"{total_records:,}")
col2.metric("Affected Records", f"{affected_records:,}")
col3.metric("Total Incidents", f"{total_incidents:,}")
col4.metric("Overall Quality Score", f"{quality_score:.2f}%")

st.progress(
    max(0.0, min(float(quality_score) / 100, 1.0)),
    text="Overall Data Quality",
)

st.divider()


# --------------------------------------------------
# SEVERITY ANALYSIS
# --------------------------------------------------

st.subheader("Incident Severity Analysis")

severity_col, dataset_col = st.columns(2)

with severity_col:
    severity_df = pd.DataFrame(
        [
            {"Severity": key, "Incidents": value}
            for key, value in severity_summary.items()
        ]
    )

    if not severity_df.empty:
        severity_chart = px.pie(
            severity_df,
            names="Severity",
            values="Incidents",
            hole=0.45,
            title="Incidents by Severity",
        )

        st.plotly_chart(
            severity_chart,
            width="stretch",
        )

with dataset_col:
    dataset_df = pd.DataFrame(
        [
            {
                "Dataset": name.title(),
                "Quality Score": details["quality_score"],
            }
            for name, details in dataset_results.items()
        ]
    )

    if not dataset_df.empty:
        dataset_chart = px.bar(
            dataset_df,
            x="Dataset",
            y="Quality Score",
            color="Dataset",
            text="Quality Score",
            title="Data Quality by Dataset",
        )

        dataset_chart.update_layout(
            yaxis_range=[0, 100],
            showlegend=False,
        )

        st.plotly_chart(
            dataset_chart,
            width="stretch",
        )

st.divider()


# --------------------------------------------------
# DATASET PERFORMANCE
# --------------------------------------------------

st.subheader("Dataset Quality Summary")

if dataset_results:
    dataset_table = pd.DataFrame(
        [
            {
                "Dataset": name.title(),
                "Total Records": details["total_records"],
                "Affected Records": details["affected_records"],
                "Incident Count": details["incident_count"],
                "Quality Score (%)": details["quality_score"],
            }
            for name, details in dataset_results.items()
        ]
    )

    st.dataframe(
        dataset_table,
        width="stretch",
        hide_index=True,
    )

st.divider()


# --------------------------------------------------
# INCIDENT RULE ANALYSIS
# --------------------------------------------------

st.subheader("Most Common Data Quality Issues")

if rule_summary:
    rule_df = pd.DataFrame(
        [
            {
                "Rule": rule,
                "Incident Count": count,
            }
            for rule, count in rule_summary.items()
        ]
    ).sort_values(
        "Incident Count",
        ascending=True,
    )

    rule_chart = px.bar(
        rule_df,
        x="Incident Count",
        y="Rule",
        orientation="h",
        title="Incidents by Validation Rule",
        text="Incident Count",
    )

    st.plotly_chart(
        rule_chart,
        width="stretch",
    )

st.divider()


# --------------------------------------------------
# INCIDENT EXPLORER
# --------------------------------------------------

st.subheader("Incident Investigation Explorer")

if not incident_df.empty:

    dataset_options = [
        "All",
        *sorted(incident_df["dataset"].dropna().unique().tolist()),
    ]

    severity_options = [
        "All",
        *sorted(incident_df["severity"].dropna().unique().tolist()),
    ]

    priority_options = [
        "All",
        *sorted(incident_df["priority"].dropna().unique().tolist()),
    ]

    filter1, filter2, filter3 = st.columns(3)

    with filter1:
        selected_dataset = st.selectbox(
            "Filter by Dataset",
            dataset_options,
        )

    with filter2:
        selected_severity = st.selectbox(
            "Filter by Severity",
            severity_options,
        )

    with filter3:
        selected_priority = st.selectbox(
            "Filter by Priority",
            priority_options,
        )

    filtered_df = incident_df.copy()

    if selected_dataset != "All":
        filtered_df = filtered_df[
            filtered_df["dataset"] == selected_dataset
        ]

    if selected_severity != "All":
        filtered_df = filtered_df[
            filtered_df["severity"] == selected_severity
        ]

    if selected_priority != "All":
        filtered_df = filtered_df[
            filtered_df["priority"] == selected_priority
        ]

    st.caption(
        f"Showing {len(filtered_df)} of {len(incident_df)} incidents"
    )

    display_columns = [
        "dataset",
        "rule_id",
        "severity",
        "priority",
        "record_id",
        "description",
        "investigation_method",
        "investigation_status",
    ]

    st.dataframe(
        filtered_df[display_columns],
        width="stretch",
        hide_index=True,
    )

    # ----------------------------------------------
    # ROOT CAUSE AND RECOMMENDATIONS
    # ----------------------------------------------

    st.subheader("Root Cause and Recommendations")

    if not filtered_df.empty:

        selected_index = st.selectbox(
            "Select an incident",
            filtered_df.index.tolist(),
            format_func=lambda index: (
                f"{filtered_df.loc[index, 'rule_id']} | "
                f"{filtered_df.loc[index, 'record_id']}"
            ),
        )

        selected_incident = filtered_df.loc[selected_index]

        st.markdown(
            f"**Dataset:** {selected_incident['dataset'].title()}"
        )

        st.markdown(
            f"**Validation Rule:** {selected_incident['rule_id']}"
        )

        st.markdown(
            f"**Description:** {selected_incident['description']}"
        )

        st.markdown(
            f"**Root Cause:** {selected_incident['root_cause']}"
        )

        st.markdown(
            f"**Business Impact:** {selected_incident['impact']}"
        )

        st.success(
            "Recommended Action: "
            f"{selected_incident['recommendation']}"
        )

        st.caption(
            "Investigation Method: "
            f"{selected_incident['investigation_method']}"
        )

    else:
        st.info("No incidents match the selected filters.")

else:
    st.info("No incidents are available in the investigation report.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Data Quality Incident Investigator | "
    "Python • Pandas • Streamlit • AWS-Ready Architecture"
)
