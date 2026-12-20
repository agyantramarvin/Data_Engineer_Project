import logging
import json
import sqlite3
from pathlib import Path
from datetime import datetime

import requests
import pandas as pd

# 1. Konfigurasi lokasi folder & file
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOG_FILE = BASE_DIR / "logs" / "pipeline.log"

RAW_JSON_PATH = DATA_DIR / "raw_weather.json"
CLEAN_CSV_PATH = DATA_DIR / "clean_weather.csv"
DB_PATH = DATA_DIR / "weather.db"

# 2. Pengaturan logging (catatan aktivitas)
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# 3. Fungsi EXTRACT (ambil data mentah dari API)
def extract():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=-7.2575&longitude=112.7521"
        "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
        "&timezone=Asia%2FJakarta"
    )
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    raw_data = response.json()

    with open(RAW_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(raw_data, f, indent=2)

    logging.info("EXTRACT berhasil: raw_weather.json diperbarui.")
    return raw_data

# 4. Fungsi TRANSFORM (bersihkan & rapikan data jadi tabel)
def transform(raw_data):
    current = raw_data.get("current", {})

    record = {
        "waktu_pengambilan": current.get("time"),
        "suhu_celsius": current.get("temperature_2m"),
        "kelembapan_persen": current.get("relative_humidity_2m"),
        "kecepatan_angin_kmh": current.get("wind_speed_10m"),
        "ingested_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    df = pd.DataFrame([record])
    df = df.dropna()
    df["kategori_suhu"] = df["suhu_celsius"].apply(
        lambda x: "Panas" if x >= 31 else ("Hangat" if x >= 26 else "Sejuk")
    )

    logging.info("TRANSFORM berhasil: 1 baris data bersih siap dimuat.")
    return df

# 5. Fungsi LOAD (simpan data bersih ke CSV & SQLite)
def load(df):
    file_exists = CLEAN_CSV_PATH.exists()
    df.to_csv(CLEAN_CSV_PATH, mode="a", header=not file_exists, index=False)

    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql("weather_surabaya", conn, if_exists="append", index=False)

    logging.info("LOAD berhasil: data ditambahkan ke CSV dan SQLite.")

# 6. Fungsi UTAMA yang menjalankan Extract -> Transform -> Load
def run_etl():
    logging.info("=== Memulai ETL Pipeline ===")
    try:
        raw_data = extract()
        clean_df = transform(raw_data)
        load(clean_df)
        logging.info("=== ETL Pipeline Selesai dengan Sukses ===\n")
    except Exception as e:
        logging.error(f"ETL Pipeline GAGAL: {e}\n")
        raise

if __name__ == "__main__":
    run_etl()
