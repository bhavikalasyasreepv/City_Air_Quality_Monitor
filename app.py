# Air Quality Monitor Project
import streamlit as st
import pandas as pd
import requests
import matplotlib.pyplot as plt
from datetime import datetime

st.set_page_config(
    page_title="City Air Quality Monitor",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 City Air Quality Monitor")
st.caption("Real-time air quality forecasts for Indian cities")

CITIES = {
    "Hyderabad": (17.3850, 78.4867),
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777)
}

def get_air_quality(city):
    lat, lon = CITIES[city]

    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "pm2_5",
        "forecast_days": 1,
        "timezone": "Asia/Kolkata"
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()

    df = pd.DataFrame({
        "Time": data["hourly"]["time"],
        "PM2.5": data["hourly"]["pm2_5"]
    })

    df["Time"] = pd.to_datetime(df["Time"])
    df = df.dropna()

    return df

def classify(value):
    if value <= 30:
        return "Good"
    elif value <= 60:
        return "Moderate"
    return "Poor"

city = st.selectbox("Select a city", list(CITIES.keys()))

if st.button("Check Air Quality"):
    try:
        with st.spinner("Fetching air quality data..."):
            df = get_air_quality(city)

        average = df["PM2.5"].mean()
        status = classify(average)

        st.subheader(f"Air Quality in {city}")

        col1, col2, col3 = st.columns(3)

        col1.metric("Average PM2.5", f"{average:.2f} µg/m³")
        col2.metric("Air Quality", status)
        col3.metric("Forecast Hours", len(df))

        st.subheader("Hourly PM2.5 Forecast")
        st.line_chart(df.set_index("Time")["PM2.5"])

        st.subheader("Five Highest Forecast Hours")
        top5 = df.nlargest(5, "PM2.5")
        top5["Status"] = top5["PM2.5"].apply(classify)
        st.dataframe(top5, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Air Quality CSV",
            csv,
            file_name=f"{city}_air_quality.csv",
            mime="text/csv"
        )

        st.success("Air quality data loaded successfully!")

    except Exception as e:
        st.error(f"Unable to fetch data: {e}")

st.divider()
st.subheader("Compare Three Indian Cities")

if st.button("Compare Hyderabad, Delhi and Mumbai"):
    results = []

    for name in CITIES:
        try:
            data = get_air_quality(name)
            avg = data["PM2.5"].mean()

            results.append({
                "City": name,
                "Average PM2.5": round(avg, 2),
                "Status": classify(avg)
            })
        except Exception:
            st.warning(f"Could not fetch data for {name}")

    if results:
        comparison = pd.DataFrame(results)
        st.dataframe(comparison, use_container_width=True)
        st.bar_chart(comparison.set_index("City")["Average PM2.5"])

st.caption("Data source: Open-Meteo Air Quality API")