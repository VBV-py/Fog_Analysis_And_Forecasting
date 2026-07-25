"""
ML model loading and prediction logic.
Loads scikit-learn / XGBoost models from joblib files
and provides prediction functions.
"""

import streamlit as st
import numpy as np
import json
from pathlib import Path

MODELS_DIR = Path(__file__).resolve().parent.parent.parent / "models"
FEATURE_COLS_FILE = MODELS_DIR / "feature_cols.txt"
METADATA_FILE = MODELS_DIR / "models_metadata.json"


@st.cache_resource
def load_model(model_name: str):
    """Load a model from disk. Cached across sessions."""
    import joblib

    metadata = load_metadata()
    model_info = metadata["models"].get(model_name)
    if model_info is None:
        raise ValueError(f"Unknown model: {model_name}")

    if model_info["type"] != "sklearn":
        raise ValueError(f"Model '{model_name}' is a PyTorch model and is not supported in this deployment.")

    model_path = MODELS_DIR / model_info["file"]
    return joblib.load(model_path)


@st.cache_data
def load_feature_cols() -> list:
    """Load the ordered list of feature column names."""
    with open(FEATURE_COLS_FILE, "r") as f:
        return [line.strip() for line in f if line.strip()]


@st.cache_data
def load_metadata() -> dict:
    """Load models metadata JSON."""
    with open(METADATA_FILE, "r") as f:
        return json.load(f)


def get_available_models() -> list:
    """Return list of models that can be served (sklearn only)."""
    metadata = load_metadata()
    return [
        name for name, info in metadata["models"].items()
        if info["type"] == "sklearn"
    ]


def compute_derived_features(
    temperature: float,
    dewpoint: float,
    wind_speed: float,
    wind_direction: float,
    hour: int = 6,
    day_of_winter: int = 45,
) -> dict:
    """
    Auto-compute derived features from raw weather inputs.
    Returns a dict of derived feature values.
    """
    # Thermodynamic features
    dewpoint_depression = temperature - dewpoint
    e = 6.112 * np.exp((17.67 * dewpoint) / (dewpoint + 243.5))
    e_s = 6.112 * np.exp((17.67 * temperature) / (temperature + 243.5))
    relative_humidity = 100.0 * (e / e_s) if e_s > 0 else 100.0
    vpd = e_s - e

    # Wind vector components
    theta = np.radians(wind_direction)
    wind_u = -wind_speed * np.sin(theta)
    wind_v = -wind_speed * np.cos(theta)

    # Cyclical temporal features
    hour_sin = np.sin(2 * np.pi * hour / 24)
    hour_cos = np.cos(2 * np.pi * hour / 24)
    day_sin = np.sin(2 * np.pi * day_of_winter / 90)
    day_cos = np.cos(2 * np.pi * day_of_winter / 90)

    return {
        "dewpoint_depression": round(dewpoint_depression, 4),
        "relative_humidity": round(min(max(relative_humidity, 0), 100), 4),
        "vpd": round(max(vpd, 0), 4),
        "wind_u": round(wind_u, 4),
        "wind_v": round(wind_v, 4),
        "hour_sin": round(hour_sin, 4),
        "hour_cos": round(hour_cos, 4),
        "day_sin": round(day_sin, 4),
        "day_cos": round(day_cos, 4),
    }


def build_feature_vector(raw_inputs: dict, derived: dict, trend_inputs: dict) -> np.ndarray:
    """
    Assemble a feature vector in the correct column order for model prediction.

    Args:
        raw_inputs: Dict with keys like 'wind_speed', 'qnh', 'cloud_cover', etc.
        derived: Dict from compute_derived_features()
        trend_inputs: Dict with lag/trend features

    Returns:
        1D numpy array of shape (30,) in the correct feature order.
    """
    feature_cols = load_feature_cols()
    all_features = {**raw_inputs, **derived, **trend_inputs}

    vector = []
    for col in feature_cols:
        val = all_features.get(col, 0.0)
        vector.append(float(val) if val is not None else 0.0)

    return np.array(vector).reshape(1, -1)


def predict_fog(model_name: str, feature_vector: np.ndarray) -> dict:
    """
    Run fog prediction using the specified model.

    Returns:
        dict with 'prediction', 'probability', 'fog_class'
    """
    model = load_model(model_name)
    prediction = int(model.predict(feature_vector)[0])

    # Get probability
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(feature_vector)[0]
        fog_probability = float(proba[1]) if len(proba) > 1 else float(proba[0])
    elif hasattr(model, "decision_function"):
        decision = model.decision_function(feature_vector)[0]
        # Sigmoid transform
        fog_probability = 1.0 / (1.0 + np.exp(-decision))
    else:
        fog_probability = float(prediction)

    # Determine fog class based on probability
    if fog_probability < 0.3:
        fog_class = "No Fog"
    elif fog_probability < 0.5:
        fog_class = "Shallow Fog"
    elif fog_probability < 0.7:
        fog_class = "Moderate Fog"
    elif fog_probability < 0.85:
        fog_class = "Dense Fog"
    else:
        fog_class = "Very Dense Fog"

    return {
        "prediction": prediction,
        "probability": round(fog_probability, 4),
        "fog_class": fog_class,
        "model_used": model_name,
    }


def get_fog_class_color(fog_class: str) -> str:
    """Return the badge CSS class for a fog severity level."""
    mapping = {
        "No Fog": "badge-nofog",
        "Shallow Fog": "badge-shallow",
        "Moderate Fog": "badge-moderate",
        "Dense Fog": "badge-dense",
        "Very Dense Fog": "badge-fog",
    }
    return mapping.get(fog_class, "badge-nofog")


def get_fog_emoji(fog_class: str) -> str:
    """Return an emoji for the fog severity level."""
    mapping = {
        "No Fog": "☀️",
        "Shallow Fog": "🌤️",
        "Moderate Fog": "🌥️",
        "Dense Fog": "🌫️",
        "Very Dense Fog": "⛔",
    }
    return mapping.get(fog_class, "❓")
