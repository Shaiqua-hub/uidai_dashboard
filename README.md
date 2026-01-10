# UIDAI Aadhaar Analytics Dashboard

An interactive Streamlit dashboard built for the UIDAI Hackathon to analyze Aadhaar enrollment, demographic updates, and biometric update trends across India.

---

## 🎯 Problem Statement
Unlocking societal trends in Aadhaar enrolment and updates using open data.

---

## ✨ Key Features

### 📊 Interactive Aadhaar Analytics Dashboard
- Unified dashboard for Aadhaar **Enrolment, Demographic Updates, and Biometric Updates**
- Built using **Streamlit** for real-time interactivity and responsiveness

---

### 🔎 Multi-Level Data Filtering
- State-level filtering
- District-level filtering
- Custom date range selection
- Filters dynamically update all charts, insights, and metrics

---

### 🗓️ Enrollment Trend Analysis (Daily & Monthly Views)
- Daily Aadhaar enrollment trends for short-term operational monitoring
- Monthly enrollment trends to evaluate long-term adoption and policy impact
- Age-group–wise enrollment aggregation:
  - 0–5 years
  - 5–17 years
  - 18+ years

---

### 🚨 Anomaly Detection Using Statistical Methods
- Z-score–based anomaly detection for:
  - Daily enrollment patterns
  - Monthly enrollment patterns
  - Demographic update volumes
- Percentile-based anomaly detection for biometric updates
- Anomalies are highlighted using **red markers**
- Warnings are displayed **only when anomalies are detected**

---

### 📈 Short-Term Enrollment Forecasting
- 7-day Aadhaar enrollment forecast using rolling average smoothing
- Next-month enrollment projection using linear regression
- Forecasts support operational planning and capacity management

---

### 🧠 Data-Driven Insights & Trend Interpretation
- Automated insights generated for each visualization
- Identification of growth, decline, and seasonal patterns
- Highlights high-activity regions and abnormal update behavior

---

### 🗺️ Demographic Update Heatmap
- State-wise monthly heatmap of demographic updates
- Reveals seasonal trends and high-frequency update regions
- Supports targeted policy and administrative planning

---

### 🧬 Biometric Update Analysis
- District-wise biometric update comparison
- Identification of districts with unusually high biometric updates
- Helps detect biometric quality issues and aging-related effects

---

### 📌 Actionable Policy Recommendations
- Each anomaly section provides operational and policy recommendations
- Supports decisions on staffing, outreach programs, and system improvements

---

### 📊 Executive Summary Metrics
- Real-time KPI cards showing:
  - Total Aadhaar Enrollments
  - Total Demographic Updates
  - Total Biometric Updates
- Metrics dynamically adapt to applied filters

---

### 🛠️ Scalable & Hackathon Relevance
- Modular CSV-based data ingestion
- Optimized for large-scale UIDAI datasets
- Designed for governance analytics and hackathon evaluation


---

## 🛠️ Tech Stack
- Python
- Streamlit
- Pandas
- Plotly
- numpy

---

## 📂 Project Structure
uidai_dashboard/
- app.py
- requirements.txt 
- README.md

data/
- api_data_aadhar_enrolment/
- api_data_aadhar_demographic/
- api_data_aadhar_biometric/


---

## 📊 Dataset Information
Due to GitHub size limitations, raw Aadhaar datasets are not included in this repository.

### Data Source
UIDAI Open Data Portal

### Required Folder Setup
Place CSV files inside the following directories before running the app:
- `api_data_aadhar_enrolment`
- `api_data_aadhar_demographic`
- `api_data_aadhar_biometric`

---

## ▶️ How to Run
```bash
pip install -r requirements.txt
streamlit run app.py

