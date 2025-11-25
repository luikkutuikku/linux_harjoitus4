#!/usr/bin/env python3
import os
from datetime import datetime

import requests
import mysql.connector
from dotenv import load_dotenv

# Ladataan .env-tiedoston arvot (API-key + DB-tiedot)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

API_KEY = os.getenv("OWM_API_KEY")
CITY = os.getenv("OWM_CITY", "Helsinki")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME", "weather_db")

if not API_KEY:
    raise RuntimeError("OWM_API_KEY puuttuu .env-tiedostosta")

URL = (
    "https://api.openweathermap.org/data/2.5/weather"
    f"?q={CITY}&appid={API_KEY}&units=metric"
)


def main():
    # 1) Hae data OpenWeatherMapista
    response = requests.get(URL, timeout=10)
    response.raise_for_status()
    data = response.json()

    temp = float(data["main"]["temp"])
    desc = data["weather"][0]["description"]
    timestamp = datetime.now()

    # 2) Yhdistä MySQL:ään
    conn = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
    )
    cursor = conn.cursor()

    # 3) Luo taulu, jos ei vielä ole
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS weather_data (
            id INT AUTO_INCREMENT PRIMARY KEY,
            city VARCHAR(50),
            temperature FLOAT,
            description VARCHAR(100),
            timestamp DATETIME
        )
        """
    )

    # 4) Tallenna rivi
    cursor.execute(
        """
        INSERT INTO weather_data (city, temperature, description, timestamp)
        VALUES (%s, %s, %s, %s)
        """,
        (CITY, temp, desc, timestamp),
    )

    conn.commit()
    cursor.close()
    conn.close()

    print(f"Data tallennettu: {CITY} {temp}°C {desc} @ {timestamp}")


if __name__ == "__main__":
    main()
