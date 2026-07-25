---
title: Day-Ahead Fog Forecasting
emoji: 🌫️
colorFrom: indigo
colorTo: gray
sdk: streamlit
sdk_version: "1.45.0"
app_file: app.py
pinned: true
license: mit
short_description: "ML-powered 24-hour fog prediction for Delhi using 10 years of METAR data"
---

# 🌫️ Day-Ahead Fog Forecasting System

Predicting winter fog at Delhi (VIDP) **24 hours in advance** using machine learning
on a decade of METAR meteorological observations.

## Features

- **Home Page:** Project overview, methodology, and model comparison
- **Interactive Dashboard:** 20+ interactive Plotly charts exploring 10 years of fog data
- **Fog Prediction:** Enter current weather conditions → get 24-hour fog probability

## Models

| Model | F1 Score | ROC-AUC |
|-------|----------|---------|
| Logistic Regression | 0.8686 | 0.9336 |
| XGBoost | 0.8649 | 0.9296 |
| Transformer | 0.8672 | 0.9314 |
| LSTM | 0.8621 | 0.9241 |

## Dataset

- **Source:** IMD METAR observations from Delhi (VIDP)
- **Period:** December–February, 2016–2026 (10 winter seasons)
- **Size:** 42,918 half-hourly observations, 30 engineered features
- **Target:** Binary fog classification (visibility < 1000m)

## Tech Stack

- **Frontend:** Streamlit
- **Charts:** Plotly (interactive hover, zoom, filter)
- **ML:** scikit-learn, XGBoost
- **Deployment:** Hugging Face Spaces
