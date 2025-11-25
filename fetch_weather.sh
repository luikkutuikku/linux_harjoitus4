#!/bin/bash
set -e

BASE_DIR="/home/ubuntu/cron_assignment"
VENV_DIR="$BASE_DIR/venv"
REQ_FILE="$BASE_DIR/requirements.txt"

# Luo virtuaaliympäristö, jos ei vielä ole
if [ ! -d "$VENV_DIR" ]; then
  echo "Luodaan virtuaaliympäristö..."
  python3 -m venv "$VENV_DIR"
fi

# Aktivoi venv
source "$VENV_DIR/bin/activate"

# Asenna riippuvuudet
if [ -f "$REQ_FILE" ]; then
  echo "Asennetaan riippuvuudet..."
  pip install --upgrade pip
  pip install -r "$REQ_FILE"
fi

# Säädata (OpenWeatherMap)
if [ -f "$BASE_DIR/fetch_weather.py" ]; then
  echo "Suoritetaan fetch_weather.py..."
  python "$BASE_DIR/fetch_weather.py"
else
  echo "fetch_weather.py ei löytynyt!"
fi

# Toinen API: kissafaktat
if [ -f "$BASE_DIR/fetch_catfacts.py" ]; then
  echo "Suoritetaan fetch_catfacts.py (2. API)..."
  python "$BASE_DIR/fetch_catfacts.py"
else
  echo "fetch_catfacts.py ei löytynyt!"
fi

echo "Valmis!"
