# Automated Weather ETL Pipeline (Surabaya)

Pipeline ETL (Extract, Transform, Load) otomatis berbasis **Python** dan **Debian Linux** yang mengambil data cuaca real-time Kota Surabaya dari Open-Meteo API, membersihkannya dengan Pandas, lalu menyimpannya ke CSV dan database SQLite.

## Arsitektur Pipeline

```mermaid
flowchart LR
    A[Open-Meteo API] -->|Extract JSON| B[data/raw_weather.json]
    B -->|Transform with Pandas| C[Data Cleaning & Feature Engineering]
    C -->|Load| D[data/clean_weather.csv]
    C -->|Load| E[data/weather.db - SQLite]
    F[Cron Scheduler] -.->|Hourly| A
```

## Struktur Proyek

```text
de-project-trial/
├── data/
│   ├── raw_weather.json      # Data mentah dari API
│   └── clean_weather.csv     # Data bersih (append per eksekusi)
├── logs/
│   └── pipeline.log          # Catatan aktivitas & error (ignored by Git)
├── scripts/
│   ├── etl_pipeline.py       # Script utama ETL + logging
│   └── run_pipeline.sh       # Wrapper Bash untuk aktivasi venv & cron
├── .gitignore
├── requirements.txt
└── README.md
```

## Cara Menjalankan

1. Clone repository:
   ```bash
   git clone <URL_REPO_GITHUB_KAMU>
   cd de-project-trial
   ```
2. Buat & aktifkan virtual environment, lalu install dependensi:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Jalankan pipeline secara manual:
   ```bash
   chmod +x scripts/run_pipeline.sh
   ./scripts/run_pipeline.sh
   ```

## Penjadwalan Otomatis (Cron)

Tambahkan baris berikut lewat `crontab -e` agar pipeline berjalan otomatis setiap jam:

```bash
0 * * * * /home/<user>/de-project-trial/scripts/run_pipeline.sh
```

## Contoh Output (`clean_weather.csv`)

| waktu_pengambilan | suhu_celsius | kelembapan_persen | kecepatan_angin_kmh | ingested_at | kategori_suhu |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 2026-12-20T22:15 | 26.2 | 96 | 5.6 | 2026-12-20 22:28:32 | Hangat |
