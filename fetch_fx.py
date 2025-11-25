#!/usr/bin/env python3
import os
from datetime import datetime

import requests
import mysql.connector
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME", "weather_db")

API_URL = "https://api.exchangerate.host/latest?base=EUR&symbols=USD"


def main():
    # Hae data API:sta
    resp = requests.get(API_URL, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    # Tarkista että rakenne on odotettu
    success = data.get("success", True)  # joissain vastauksissa ei ole success-avinta
    if not success:
        print(f"FX API error: {data}")
        return

    rates = data.get("rates")
    if not isinstance(rates, dict) or "USD" not in rates:
        print(f"FX API unexpected response (no rates['USD']): {data}")
        return

    base = data.get("base", "EUR")
    symbol = "USD"
    rate = float(rates[symbol])
    fetched_at = datetime.now()

    # Tallenna MySQL:ään
    conn = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
    )
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS fx_data (
            id INT AUTO_INCREMENT PRIMARY KEY,
            base VARCHAR(10),
            symbol VARCHAR(10),
            rate DOUBLE,
            fetched_at DATETIME
        )
        """
    )

    cur.execute(
        "INSERT INTO fx_data (base, symbol, rate, fetched_at) VALUES (%s, %s, %s, %s)",
        (base, symbol, rate, fetched_at),
    )

    conn.commit()
    cur.close()
    conn.close()

    print(f"FX data saved: {base}->{symbol} {rate} @ {fetched_at}")


if __name__ == "__main__":
    main()
