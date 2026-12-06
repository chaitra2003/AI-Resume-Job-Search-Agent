
import streamlit as st
import pandas as pd
import os
from datetime import date

st.set_page_config(
    page_title="Job Application Tracker",
    page_icon="📋"
)

st.title("📋 Job Application Tracker")
st.write("Track all your job applications in one place.")

FILE_NAME = "applications.csv"

# Load existing applications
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

st.subheader("➕ Add a Job Application")

with st.form("application_form"):
    company = st.text_input("Company Name")
    role = st.text_input("Job Role")
    application_date = st.date_input(
        "Application Date",
        value=date.today()
    )

    status = st.selectbox(
        "Application Status",
        ["Not Applied", "Applied", "Interview", "Rejected", "Offer"]
    )

    notes = st.text_area("Notes")

    submitted = st.form_submit_button("Save Application")

    if submitted:
        if company.strip() and role.strip():
            new_application = pd.DataFrame([{
                "Company": company,
                "Job Role": role,
                "Application Date": str(application_date),
                "Status": status,
                "Notes": notes
            }])

            df = pd.concat(
                [df, new_application],
                ignore_index=True
            )

            df.to_csv(FILE_NAME, index=False)

            st.success("Application saved successfully!")
            st.rerun()
        else:
            st.warning("Please enter both company name and job role.")

st.divider()


st.divider()

st.subheader("📌 My Applications")

if not df.empty:
    st.write("You can edit details or delete rows directly in this table.")

    edited_df = st.data_editor(
        df,
        use_container_width=True,
        num_rows="dynamic",
        key="applications_editor"
    )

    if st.button("💾 Save Changes"):
        edited_df.to_csv(FILE_NAME, index=False)
        st.success("Your changes have been saved!")
        st.rerun()

    st.download_button(
        "Download Application Tracker",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="my_applications.csv",
        mime="text/csv"
    )
else:
    st.info("No applications added yet. Add your first job above.")
