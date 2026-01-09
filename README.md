# UIDAI Aadhaar Analytics Dashboard

An interactive Streamlit dashboard built for the UIDAI Hackathon to analyze Aadhaar enrollment, demographic updates, and biometric update trends across India.

---

## 🎯 Problem Statement
Unlocking societal trends in Aadhaar enrolment and updates using open data.

---

## 🚀 Features
- State and district-level analysis
- Monthly enrollment trend analysis
- Interactive filters (date, state, district)
- Visual heatmaps for demographic and biometric updates
- Auto-generated policy insights
- Privacy-preserving aggregated analytics

---

## 🛠️ Tech Stack
- Python
- Streamlit
- Pandas
- Plotly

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

