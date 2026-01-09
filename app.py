import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(
    page_title="UIDAI Aadhaar Analytics Dashboard",
    layout="wide"
)

st.title("UIDAI Aadhaar Enrollment, Demographic & Biometric Insights")
st.markdown("Hackathon Dashboard | Data-driven insights for policymakers")

def load_csv_folder(folder_path):
    all_files = os.listdir(folder_path)
    df_list = []

    for file in all_files:
        if file.endswith(".csv"):
            file_path = os.path.join(folder_path, file)
            df = pd.read_csv(file_path)
            df_list.append(df)

    return pd.concat(df_list, ignore_index=True)

enroll_df = load_csv_folder("data/api_data_aadhar_enrolment")
demo_df = load_csv_folder("data/api_data_aadhar_demographic")
bio_df = load_csv_folder("data/api_data_aadhar_biometric")

for df in [enroll_df, demo_df, bio_df]:
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['state'] = df['state'].str.title()
    df['district'] = df['district'].str.title()

st.sidebar.header("Filters")

selected_state = st.sidebar.selectbox(
    "Select State",
    ["All"] + sorted(enroll_df['state'].dropna().unique())
)

if selected_state != "All":
    enroll_df = enroll_df[enroll_df['state'] == selected_state]
    demo_df = demo_df[demo_df['state'] == selected_state]
    bio_df = bio_df[bio_df['state'] == selected_state]

selected_district = st.sidebar.selectbox(
    "Select District",
    ["All"] + sorted(enroll_df['district'].dropna().unique())
)

if selected_district != "All":
    enroll_df = enroll_df[enroll_df['district'] == selected_district]
    demo_df = demo_df[demo_df['district'] == selected_district]
    bio_df = bio_df[bio_df['district'] == selected_district]

tab1, tab2, tab3 = st.tabs([
    "Enrollment Trends",
    "Demographic Updates",
    "Biometric Updates"
])

with tab1:
    view = st.radio(
        "Select View",
        ["Monthly", "Daily"],
        horizontal=True,
        key="tab1_view"
    )

    enroll_df['total_enrollment'] = (
        enroll_df['age_0_5'] +
        enroll_df['age_5_17'] +
        enroll_df['age_18_greater']
    )

    if view == "Daily":
        st.subheader("Aadhaar Enrollment by Age Group")

        enroll_summary = enroll_df.groupby(
            'date', as_index=False
        )['total_enrollment'].sum()

        fig = px.line(
            enroll_summary,
            x='date',
            y='total_enrollment',
            title="Total Aadhaar Enrollment Over Time"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        **Insight:**  
        Enrollment trends help identify policy impact periods and outreach effectiveness.
        """)

    else:
        st.subheader("Monthly Aadhaar Enrollment Trend")

        enroll_df['month'] = enroll_df['date'].dt.to_period('M').astype(str)

        monthly_enroll = enroll_df.groupby(
            'month', as_index=False
        )['total_enrollment'].sum()

        fig = px.line(
            monthly_enroll,
            x='month',
            y='total_enrollment',
            title="Monthly Aadhaar Enrollment Trend"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        **Insight:**  
        Monthly trends reveal the effectiveness of enrollment drives and seasonal policy impact.
        """)


with tab2:
    st.subheader("Demographic Update Patterns")

    demo_df['total_demo_updates'] = (
        demo_df['demo_age_5_17'] +
        demo_df['demo_age_17_']
    )

    demo_summary = demo_df.groupby('state', as_index=False)[
        ['total_demo_updates']
    ].sum()

    fig = px.bar(
        demo_summary,
        x='state',
        y='total_demo_updates',
        title="State-wise Demographic Updates"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    **Insight:**  
    Higher demographic updates indicate migration, urbanization, and digital service adoption.
    """)

with tab3:
    st.subheader("Biometric Update Trends")

    bio_df['total_bio_updates'] = (
        bio_df['bio_age_5_17'] +
        bio_df['bio_age_17_']
    )

    bio_summary = bio_df.groupby('district', as_index=False)[
        ['total_bio_updates']
    ].sum()

    fig = px.bar(
        bio_summary,
        x='district',
        y='total_bio_updates',
        title="District-wise Biometric Updates"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    **Insight:**  
    Frequent biometric updates may indicate aging population or biometric quality challenges.
    """)

    min_date = enroll_df['date'].min()
    max_date = enroll_df['date'].max()

    date_range = st.sidebar.date_input(
        "Select Date Range",
        [min_date, max_date]
    )

    enroll_df = enroll_df[
        (enroll_df['date'] >= pd.to_datetime(date_range[0])) &
        (enroll_df['date'] <= pd.to_datetime(date_range[1]))
        ]
    demo_df = demo_df[
        (demo_df['date'] >= pd.to_datetime(date_range[0])) &
        (demo_df['date'] <= pd.to_datetime(date_range[1]))
        ]
    bio_df = bio_df[
        (bio_df['date'] >= pd.to_datetime(date_range[0])) &
        (bio_df['date'] <= pd.to_datetime(date_range[1]))
        ]

col1, col2, col3 = st.columns(3)

col1.metric("Total Enrollments", int(enroll_df['total_enrollment'].sum()))
col2.metric("Demographic Updates", int(demo_df['total_demo_updates'].sum()))
col3.metric("Biometric Updates", int(bio_df['total_bio_updates'].sum()))




