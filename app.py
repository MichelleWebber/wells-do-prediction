
import streamlit as st
import requests
from datetime import datetime

API_URL = "https://wells-do-prediction.onrender.com"

st.set_page_config(
    page_title="Wells Estuary DO Predictor",
    page_icon="🌊",
    layout="centered"
)

st.title("🌊 Wells Estuary")
st.subheader("Dissolved Oxygen Prediction")

st.write(
    "Estimate dissolved oxygen concentrations using "
    "meteorological conditions and water level."
)

st.divider()

st.header("Environmental Conditions")

with st.form("prediction_form"):

    col1, col2 = st.columns(2)

    with col1:
        wind_speed = st.number_input(
            "Wind Speed",
            min_value=0.0,
            value=2.0
        )

        wind_direction = st.number_input(
            "Wind Direction (degrees)",
            min_value=0.0,
            max_value=359.0,
            value=248.0
        )

        air_temp = st.number_input(
            "Air Temperature (°C)",
            value=3.9
        )

        precipitation = st.number_input(
            "Precipitation",
            min_value=0.0,
            value=0.0
        )

    with col2:
        pressure = st.number_input(
            "Barometric Pressure",
            value=1015.0
        )

        humidity = st.number_input(
            "Relative Humidity (%)",
            min_value=0.0,
            max_value=100.0,
            value=50.0
        )

        par = st.number_input(
            "Total PAR",
            min_value=0.0,
            value=775.0
        )

        water_level = st.number_input(
            "Water Level",
            value=1.28
        )

    prediction_time = st.datetime_input(
        "Observation Date and Time",
        value=datetime(2026, 12, 8, 9, 45)
    )

    submitted = st.form_submit_button(
        "Predict Dissolved Oxygen",
        use_container_width=True
    )

if submitted:

    payload = {
        "timestamp": prediction_time.isoformat(),
        "WSpd": wind_speed,
        "Wdir": wind_direction,
        "ATemp": air_temp,
        "TotPrcp": precipitation,
        "BP": pressure,
        "RH": humidity,
        "TotPAR": par,
        "Level": water_level
    }

    try:
        response = requests.post(
            f"{API_URL}/predict",
            json=payload,
            timeout=60
        )

        response.raise_for_status()
        result = response.json()

        st.divider()
        st.success("Prediction successful!")

        st.metric(
            "Predicted Dissolved Oxygen",
            f"{result['predicted_DO_mg_L']:.3f} mg/L"
        )

        st.caption(
            f"Observation: {result['timestamp']}"
        )

    except requests.exceptions.RequestException as e:
        st.error(f"Prediction request failed: {e}")
