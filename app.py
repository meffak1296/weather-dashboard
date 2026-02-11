import streamlit as st
import requests
import os
from dotenv import load_dotenv
import pandas as pd
import plotly.express as px
# Load API key from .env
load_dotenv()
API_KEY = os.getenv("API_KEY")

st.set_page_config(page_title="Weather Dashboard", layout="wide")

st.title("🌤️ Weather Dashboard")
st.write("Real-time weather & forecast using OpenWeatherMap API")

# ------------------------------
# Sidebar Input
# ------------------------------
city = st.sidebar.text_input("Enter City Name", "Karachi")
units = st.sidebar.selectbox("Units", ["metric", "imperial"])
# ------------------------------
# 1. Geocoding API
# ------------------------------
def get_lat_lon(city):
    url = f"https://api.openweathermap.org/geo/1.0/direct"
    params = {
        "q": city,
        "limit": 1,
        "appid": API_KEY
    }
    res = requests.get(url, params=params).json()
    if res:
        return res[0]["lat"], res[0]["lon"], res[0]["country"]
    return None, None, None
    # ------------------------------
# 2. Current Weather API
# ------------------------------
def get_current_weather(lat, lon):
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY,
        "units": units
    }
    return requests.get(url, params=params).json()

# ------------------------------
# 3. Forecast API (Hourly + Daily)
# ------------------------------
def get_forecast(lat, lon):
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY,
        "units": units
    }
    return requests.get(url, params=params).json()

# ------------------------------
# App Logic
# ------------------------------
if city:
    lat, lon, country = get_lat_lon(city)

    if lat:
        current = get_current_weather(lat, lon)
        forecast = get_forecast(lat, lon)

        # ------------------------------
        # Current Weather Display
        # ------------------------------
        col1, col2, col3 = st.columns(3)

        col1.metric("🌡️ Temperature", f"{current['main']['temp']}°")
        col2.metric("💧 Humidity", f"{current['main']['humidity']}%")
        col3.metric("🌬️ Wind Speed", f"{current['wind']['speed']} m/s")

        st.subheader(f"📍 {city}, {country}")
        st.write(current["weather"][0]["description"].title())

        # ------------------------------
        # Hourly Forecast (Next 24 hrs)
        # ------------------------------
        hourly_data = []
        for item in forecast["list"][:8]:
            hourly_data.append({
                "Time": item["dt_txt"],
                "Temperature": item["main"]["temp"]
            })

        df_hourly = pd.DataFrame(hourly_data)

        fig_hourly = px.line(
            df_hourly,
            x="Time",
            y="Temperature",
            title="⏱️ Next 24 Hours Temperature"
        )

        st.plotly_chart(fig_hourly, use_container_width=True)

        # ------------------------------
        # 5-Day Forecast
        # ------------------------------
        daily_data = []
        for item in forecast["list"]:
            if "12:00:00" in item["dt_txt"]:
                daily_data.append({
                    "Date": item["dt_txt"].split(" ")[0],
                    "Temperature": item["main"]["temp"]
                })

        df_daily = pd.DataFrame(daily_data)

        fig_daily = px.bar(
            df_daily,
            x="Date",
            y="Temperature",
            title="📅 5-Day Forecast"
        )

        st.plotly_chart(fig_daily, use_container_width=True)

    else:
        st.error("City not found ❌")