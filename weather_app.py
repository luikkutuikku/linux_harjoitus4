#!/usr/bin/env python3
import os

import mysql.connector
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME", "weather_db")


@st.cache(ttl=60)
def load_weather(limit=50):
    conn = mysql.connector.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
    )
    query = """
        SELECT city, temperature, description, timestamp
        FROM weather_data
        ORDER BY timestamp DESC
        LIMIT %s
    """
    df = pd.read_sql(query, conn, params=(limit,))
    conn.close()
    return df


@st.cache(ttl=60)
def load_catfacts(limit=50):
    conn = mysql.connector.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
    )
    query = """
        SELECT fact, length, fetched_at
        FROM cat_facts
        ORDER BY fetched_at DESC
        LIMIT %s
    """
    df = pd.read_sql(query, conn, params=(limit,))
    conn.close()
    return df


st.set_page_config(
    page_title="Harjoitus 4 – Sää + toinen API",
    page_icon="☁️",
    layout="centered",
)

# Takaisin etusivulle -nappi
st.markdown(
    '<a href="/" style="display:inline-block;padding:0.35rem 0.9rem;'
    'border-radius:9999px;background:#020617;color:#e5e7eb;'
    'text-decoration:none;font-size:0.85rem;margin-bottom:1rem;">'
    '← Takaisin etusivulle</a>',
    unsafe_allow_html=True,
)

st.title("Harjoitus 4 – Säädata + toinen API")

st.write(
    "Tällä sivulla on kaksi osiota:"
    "<br>- OpenWeatherMap-säädata MySQL-tietokannassa"
    "<br>- Toinen API: kissafaktat (catfact.ninja) samassa MySQL-kannassa",
    unsafe_allow_html=True,
)

# --- SÄÄDATA ---

st.header("Säädata Helsingistä (OpenWeatherMap)")
weather_df = load_weather()

if weather_df.empty:
    st.warning(
        "Säätietokannassa ei ole vielä dataa. "
        "Odota, että cron-jobi on ajanut fetch_weather.py:n."
    )
else:
    last = weather_df.iloc[0]

    st.subheader("Viimeisin säähavainto")
    st.metric("Lämpötila", f"{last['temperature']:.1f} °C")
    st.write(f"Kuvaus: **{last['description']}**")
    st.write(f"Aikaleima: {last['timestamp']}")

    st.subheader("Viimeiset havainnot")
    st.dataframe(weather_df)

    st.subheader("Lämpötilakäyrä")
    chart_df = weather_df.sort_values("timestamp").set_index("timestamp")[["temperature"]]
    st.line_chart(chart_df)

st.markdown("---")

# --- TOINEN API: KISSAFAKTAT ---

st.header("Toinen API – Kissafaktat (catfact.ninja)")

try:
    cat_df = load_catfacts()
except Exception:
    cat_df = pd.DataFrame()

if cat_df.empty:
    st.warning(
        "cat_facts-taulussa ei ole vielä rivejä. "
        "Odota, että cron-jobi on ajanut fetch_catfacts.py:n ainakin kerran."
    )
else:
    last_cat = cat_df.iloc[0]

    st.subheader("Viimeisin kissafakta")
    st.write(last_cat["fact"])
    st.write(f"Pituus: {last_cat['length']} merkkiä")
    st.write(f"Aikaleima: {last_cat['fetched_at']}")

    st.subheader("Viimeiset faktat")
    st.dataframe(cat_df)
