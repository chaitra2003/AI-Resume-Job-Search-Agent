
import streamlit as st
import pandas as pd
import os

st.set_page_config(
    page_title="Application Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Job Application Dashboard")
st.write("View your job application statistics in one place.")

FILE_NAME = "applications.csv"

if os.path.exists(FILE_NAME):
    df = pd.read_csv(FILE_NAME)
else:
    df = pd.DataFrame(columns=[
        "Company",
        "Job Role",
        "Application Date",
        "Status",
        "Notes"
    ])

if df.empty:
    st.info("No applications found. Add applications using Job Application Tracker.")
else:
    total = len(df)
    applied = (df["Status"] == "Applied").sum()
    interviews = (df["Status"] == "Interview").sum()
    rejected = (df["Status"] == "Rejected").sum()
    offers = (df["Status"] == "Offer").sum()
    not_applied = (df["Status"] == "Not Applied").sum()

    st.subheader("Your Application Statistics")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Jobs", total)
    col2.metric("Applied", int(applied))
    col3.metric("Interviews", int(interviews))

    col4, col5, col6 = st.columns(3)

    col4.metric("Offers", int(offers))
    col5.metric("Rejected", int(rejected))
    col6.metric("Not Applied", int(not_applied))

    st.divider()

    st.subheader("Application Status Overview")

    chart_data = pd.DataFrame({
        "Status": [
            "Applied",
            "Interview",
            "Rejected",
            "Offer",
            "Not Applied"
        ],
        "Number of Jobs": [
            applied,
            interviews,
            rejected,
            offers,
            not_applied
        ]
    })

    st.bar_chart(
        chart_data.set_index("Status")
    )

    st.divider()

    st.subheader("All Job Applications")
    st.dataframe(df, use_container_width=True)
