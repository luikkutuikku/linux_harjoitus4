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

API_URL = "https://catfact.ninja/fact"


def main():
    # Hae data API:sta
    resp = requests.get(API_URL, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    fact = data.get("fact")
    length = data.get("length")
    if not fact:
        print(f"Cat API unexpected response: {data}")
        return

    fetched_at = datetime.now()

    # Yhteys MySQL:ään
    conn = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
    )
    cur = conn.cursor()

    # Taulu, jos ei vielä ole
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS cat_facts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            fact TEXT,
            length INT,
            fetched_at DATETIME
        )
        """
    )

    # Talleta rivi
    cur.execute(
        "INSERT INTO cat_facts (fact, length, fetched_at) VALUES (%s, %s, %s)",
        (fact, length, fetched_at),
    )

    conn.commit()
    cur.close()
    conn.close()

    print(f"Cat fact saved ({length} chars) @ {fetched_at}")


if __name__ == "__main__":
    main()
