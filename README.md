# Energy Commodity Shock Monitor

This project monitors oil and refined-product price shocks using a CC0 Kaggle dataset derived from the U.S. Energy Information Administration.

## Goal

Provide a deployable market-monitoring tool that highlights abnormal daily commodity moves, rolling volatility, and scenario stress tests across crude and refined products.

## Dataset

- Kaggle ref: `lakshmi2305/wti-crude-oil-prices`
- License: `CC0-1.0`
- Update frequency: `weekly`
- Files used: `eia_energy_prices.csv`

Latest validation run found:

- `5,000` rows
- `9` tracked products
- coverage from `2024-08-12` through `2026-06-08`
- current highest trailing volatility: `Kerosene-Type Jet Fuel`
- current largest 20-day z-score magnitude: `Carb Diesel`

## Structure

- `app.py`: Streamlit dashboard for commodity shock monitoring.
- `scripts/validate_dataset.py`: dataset checks and summary artifact.
- `scripts/build_dashboard_snapshot.py`: creates a deployable dashboard snapshot.
- `src/energy_commodity_shock_monitor/dataset.py`: CSV loading helpers.
- `src/energy_commodity_shock_monitor/analytics.py`: shock and volatility calculations.
- `artifacts/`: generated validation and dashboard outputs.

## How To Run

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe scripts/validate_dataset.py
.venv\Scripts\python.exe scripts/build_dashboard_snapshot.py
.venv\Scripts\python.exe -m streamlit run app.py
```

Local app URL after startup:

- [http://127.0.0.1:8503](http://127.0.0.1:8503)

## Use Case

This is a different portfolio asset from the German power forecaster. Instead of predicting load, it supports market-shock monitoring for energy commodities and refined products.

## Deployment Notes

- The app reads `artifacts/dashboard_snapshot.json`, so hosted deployment does not need the raw Kaggle CSV at runtime.
- The local one-click launcher is [Open Commodity Shock Monitor.bat](C:/Users/USER/Documents/Energy%20Kaggle%20Agent/Open%20Commodity%20Shock%20Monitor.bat).
