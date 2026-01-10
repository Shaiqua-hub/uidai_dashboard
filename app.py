import streamlit as st
import pandas as pd
import plotly.express as px
import os
import numpy as np


st.set_page_config(
    page_title="UIDAI Aadhaar Analytics Dashboard",
    layout="wide"
)

st.title("UIDAI Aadhaar Enrollment, Demographic & Biometric Analysis")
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

        daily_change = enroll_summary['total_enrollment'].pct_change().mean() * 100

        if daily_change > 0:
            st.info(
                f"**Trend Analysis:** Daily Aadhaar enrollments show an average growth of "
                f"{daily_change:.2f}%, indicating steady operational throughput."
            )
        else:
            st.warning(
                f"**Trend Analysis:** Daily Aadhaar enrollments show an average decline of "
                f"{abs(daily_change):.2f}%, possibly due to temporary operational or access constraints."
            )
        st.subheader("Daily Enrollment Anomaly Detection")

        mean = enroll_summary['total_enrollment'].mean()
        std = enroll_summary['total_enrollment'].std()

        enroll_summary['z_score'] = (
                (enroll_summary['total_enrollment'] - mean) / std
        )

        enroll_summary['anomaly_flag'] = enroll_summary['z_score'].abs() > 2

        fig = px.line(
            enroll_summary,
            x='date',
            y='total_enrollment',
            title="Anomalous Daily Enrollment Patterns"
        )

        fig.add_scatter(
            x=enroll_summary[enroll_summary['anomaly_flag']]['date'],
            y=enroll_summary[enroll_summary['anomaly_flag']]['total_enrollment'],
            mode='markers',
            marker=dict(size=9,color='red'),
            name='Anomaly'
        )

        st.plotly_chart(fig, use_container_width=True)
        if enroll_summary['anomaly_flag'].any():
            st.warning(
                "⚠️ **Anomaly Detected:** "
                "Certain days exhibit unusually high or low Aadhaar enrollment volumes "
                "compared to normal daily patterns. This may result from localized enrollment drives, "
                "system downtime, weather disruptions, or access limitations."
            )
        st.success(
            "✅ **Recommended Action:** "
            "Examine operational logs and enrollment center activity on flagged days. "
            "Ensure adequate staffing, system availability, and contingency planning "
            "to maintain consistent daily enrollment performance."
        )
        st.subheader("Flagged Anomalous Days")

        st.dataframe(
            enroll_summary[enroll_summary['anomaly_flag']]
            [['date', 'total_enrollment', 'z_score']]
            .sort_values(by='z_score', ascending=False)
            .reset_index(drop=True)
        )
        WINDOW = 7
        enroll_summary = enroll_summary.sort_values('date')
        enroll_summary['rolling_mean'] = enroll_summary['total_enrollment'].rolling(WINDOW).mean()

        forecast_days = 7
        last_date = enroll_summary['date'].max()
        future_dates = pd.date_range(last_date + pd.Timedelta(days=1), periods=forecast_days)

        forecast_df = pd.DataFrame({
            'date': future_dates,
            'forecast_enrollment': [enroll_summary['rolling_mean'].iloc[-1]] * forecast_days
        })
        fig = px.line(forecast_df, x='date', y='forecast_enrollment',
                      title="7-Day Enrollment Forecast")
        st.plotly_chart(fig, use_container_width=True)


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
        growth = monthly_enroll['total_enrollment'].pct_change().mean() * 100

        if growth > 0:
            st.success(
                f"**Trend Analysis:** Enrollment shows an average monthly growth of "
                f"{growth:.2f}%, indicating improving Aadhaar adoption."
            )
        else:
            st.error(
                f"**Trend Analysis:** Enrollment shows an average monthly decline of "
                f"{abs(growth):.2f}%, indicating need for policy intervention."
            )
        st.subheader("Enrollment Anomaly Detection")

        # Z-score based anomaly detection
        mean = monthly_enroll['total_enrollment'].mean()
        std = monthly_enroll['total_enrollment'].std()

        monthly_enroll['z_score'] = (
                (monthly_enroll['total_enrollment'] - mean) / std
        )

        monthly_enroll['anomaly_flag'] = monthly_enroll['z_score'].abs() > 2

        fig = px.line(
            monthly_enroll,
            x='month',
            y='total_enrollment',
            title="Anomalous Enrollment Patterns Over Time"
        )

        fig.add_scatter(
            x=monthly_enroll.loc[monthly_enroll['anomaly_flag'], 'month'],
            y=monthly_enroll.loc[monthly_enroll['anomaly_flag'], 'total_enrollment'],
            mode='markers',
            marker=dict(
                size=14,
                color='red',
                symbol='circle'
            ),
            name='Anomaly'
        )

        st.plotly_chart(fig, use_container_width=True)

        if monthly_enroll['anomaly_flag'].any():
            st.warning(
                "⚠️ **Anomaly Detected:** "
                "Certain periods show abnormal spikes or drops in Aadhaar enrollments "
                "compared to historical trends. This may reflect special enrollment drives, "
                "policy interventions, or temporary reporting irregularities."
            )

            st.success(
                "✅ **Recommended Action:** "
                "Review operational logs and policy events during flagged periods to "
                "distinguish genuine demand surges from data or process-related issues."
            )

        #  FORECAST
        x = np.arange(len(monthly_enroll))
        y = monthly_enroll['total_enrollment']
        coef = np.polyfit(x, y, 1)
        forecast = coef[0] * (x[-1] + 1) + coef[1]

        st.metric("Next Month Enrollment Forecast", int(forecast))

with tab2:
    st.subheader("Demographic Update Heatmap")

    demo_df['month'] = demo_df['date'].dt.to_period('M').astype(str)

    demo_df['total_demo_updates'] = (
        demo_df['demo_age_5_17'] +
        demo_df['demo_age_17_']
    )

    heatmap_df = demo_df.groupby(
        ['state', 'month'],
        as_index=False
    )['total_demo_updates'].sum()

    fig = px.density_heatmap(
        heatmap_df,
        x='month',
        y='state',
        z='total_demo_updates',
        color_continuous_scale='Blues',
        title="State-wise Demographic Updates Heatmap"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    **Insight:**  
    Heatmap reveals seasonal demographic update patterns and highlights states with abnormal update frequency, supporting targeted interventions and policy planning.
    """)
    demo_summary = demo_df.groupby('state', as_index=False).agg(
        total_demo_updates=('total_demo_updates', 'sum')
    )
    top_demo_state = demo_summary.sort_values(
        by='total_demo_updates', ascending=False
    ).iloc[0]

    st.info(
        f"**Trend Analysis:** {top_demo_state['state']} leads in demographic updates, "
        "suggesting higher migration or address/mobile changes."
    )
    st.subheader("Demographic Update Anomaly Detection")
    anomaly_df = heatmap_df.copy()
    mean = anomaly_df['total_demo_updates'].mean()
    std = anomaly_df['total_demo_updates'].std()
    anomaly_df['z_score'] = (anomaly_df['total_demo_updates'] - mean) / std
    anomaly_df['anomaly_flag'] = anomaly_df['z_score'].abs() > 2

    fig = px.scatter(
        anomaly_df, x='month', y='total_demo_updates',
        color='anomaly_flag',
        color_discrete_map={True: 'red', False: 'blue'},
        hover_data=['state', 'z_score']
    )
    st.plotly_chart(fig, use_container_width=True)


    st.subheader("Flagged Anomalous States & Periods")

    st.dataframe(
        anomaly_df[anomaly_df['anomaly_flag']]
        .sort_values(by='z_score', ascending=False)
        .reset_index(drop=True)
    )
    if anomaly_df['anomaly_flag'].any():
      st.warning("⚠️ **Anomaly Detected:** Unusual demographic update activity.This may indicate increased population mobility,"
      "large-scale address or contact detail changes, or the impact of targeted government initiatives.")

    #  RECOMMENDATION
    st.success(
        "✅ **Recommended Action:** "
        "Cross-validate demographic update spikes with migration statistics, welfare scheme rollouts, "
        "and administrative boundary changes. Deploy targeted outreach or temporary update facilities "
        "in high-activity areas to ensure service continuity and data accuracy."
    )
    # FORECAST
    x = np.arange(len(anomaly_df))
    y = anomaly_df['total_demo_updates']
    coef = np.polyfit(x, y, 1)
    st.metric("Next Month Demographic Update Forecast", int(coef[0] * (x[-1] + 1) + coef[1]))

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

    top_bio_district = bio_summary.sort_values(
        by='total_bio_updates', ascending=False
    ).iloc[0]

    st.info(
        f"**Trend Analysis:** {top_bio_district['district']} shows high biometric updates, "
        "possibly due to aging population or biometric quality issues."
    )

    st.subheader("Biometric Update Anomaly Detection")

    bio_anomaly = bio_df.groupby(
        'district', as_index=False
    )['total_bio_updates'].sum()

    # Threshold = Top 5%
    threshold = bio_anomaly['total_bio_updates'].quantile(0.95)

    bio_anomaly['anomaly_flag'] = (
            bio_anomaly['total_bio_updates'] > threshold
    )

    # Plot
    fig = px.bar(
        bio_anomaly.sort_values('total_bio_updates', ascending=False).head(20),
        x='district',
        y='total_bio_updates',
        color='anomaly_flag',
        color_discrete_map={True: 'red', False: 'blue'},
        title="Districts with Unusually High Biometric Updates"
    )

    st.plotly_chart(fig, use_container_width=True)
    if bio_anomaly['anomaly_flag'].any():
       st.warning("⚠️ **Anomaly Detected:** "
        "This district shows an unusually high number of biometric updates compared to normal trends. "
        "Possible reasons include biometric quality issues, repeated authentication failures, "
        "or aging-related biometric changes."
       )

    st.success(
        "✅ **Recommended Action:** "
        "Initiate biometric quality audits, recalibrate devices, and enhance operator training "
        "to reduce repeat biometric updates."
    )

    # FORECAST
    forecast_val = bio_summary['total_bio_updates'].mean()
    st.metric("Expected Avg Biometric Updates (Next Period)", int(forecast_val))


col1, col2, col3 = st.columns(3)

col1.metric("Total Enrollments", int(enroll_df['total_enrollment'].sum()))
col2.metric("Demographic Updates", int(demo_df['total_demo_updates'].sum()))
col3.metric("Biometric Updates", int(bio_df['total_bio_updates'].sum()))




