"""
predict_api.py
──────────────
Core prediction pipeline:
  1. Soil CNN  → soil type
  2. OpenWeather API → weather (with fallback)
  3. SoilGrids API   → pH, organic carbon (with fallback)
  4. RandomForest    → top-3 crop predictions
"""
import os, sys, asyncio
import numpy as np
import joblib

# ── Adjust path so cnn/ module is importable ─────────────────────────────────
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)

from cnn.predict_soil import predict_soil_from_bytes
from backend.utils import root_path, crop_info

import httpx

# ── OpenWeather API key — replace with real key for live data ─────────────────
OPENWEATHER_API_KEY = "demo"          # set to your real key; fallback runs automatically

# ── Model paths ───────────────────────────────────────────────────────────────
ML_MODEL_PATH = root_path("models", "crop_model.pkl")

_ml_model = None

def _load_ml_model():
    global _ml_model
    if _ml_model is None:
        _ml_model = joblib.load(ML_MODEL_PATH)
    return _ml_model


# ── Weather ───────────────────────────────────────────────────────────────────
async def _fetch_weather(lat: float, lon: float):
    try:
        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?lat={lat}&lon={lon}&appid={OPENWEATHER_API_KEY}&units=metric"
        )
        async with httpx.AsyncClient(timeout=8) as client:
            r = await client.get(url)
        if r.status_code != 200:
            raise ValueError(f"HTTP {r.status_code}")
        d         = r.json()
        temp      = float(d["main"]["temp"])
        humidity  = float(d["main"]["humidity"])
        rainfall  = float(d.get("rain", {}).get("1h", 0) or d.get("rain", {}).get("3h", 0) or 0)
        location  = d.get("name", "Unknown")
        return temp, humidity, rainfall, location
    except Exception as e:
        # Deterministic fallback based on lat/lon (tropical/temperate heuristic)
        if lat < 0:     temp = 22.0
        elif lat < 23:  temp = 30.0
        elif lat < 40:  temp = 24.0
        else:           temp = 15.0
        humidity = 68.0
        rainfall = 85.0
        return temp, humidity, rainfall, f"Location ({lat:.2f}, {lon:.2f})"


# ── SoilGrids ─────────────────────────────────────────────────────────────────
async def _fetch_soil(lat: float, lon: float):
    try:
        url = (
            "https://rest.isric.org/soilgrids/v2.0/properties/query"
            f"?lon={lon}&lat={lat}&property=phh2o&property=soc&depth=0-5cm&value=mean"
        )
        async with httpx.AsyncClient(timeout=12) as client:
            r = await client.get(url)
        if r.status_code != 200:
            raise ValueError(f"HTTP {r.status_code}")
        d      = r.json()
        layers = {l["name"]: l["depths"][0]["values"]["mean"] for l in d["properties"]["layers"]}
        ph  = (layers.get("phh2o") or 650) / 100.0
        soc = (layers.get("soc")   or 150) / 10.0
        return round(ph, 2), round(soc, 2)
    except Exception:
        return 6.5, 1.5


# ── ML prediction ─────────────────────────────────────────────────────────────
def _predict_crops(N, P, K, temp, humidity, ph, rainfall):
    model  = _load_ml_model()
    feat   = np.array([[N, P, K, temp, humidity, ph, rainfall]])
    proba  = model.predict_proba(feat)[0]
    top3   = np.argsort(proba)[::-1][:3]
    return [(model.classes_[i], float(proba[i])) for i in top3]


# ── Soil image validation ──────────────────────────────────────────────────────
def _validate_soil_image(soil_type: str, soil_conf: float, min_confidence: float = 0.25) -> bool:
    """Validate if uploaded image is actually a soil image based on CNN confidence"""
    if soil_conf < min_confidence:
        return False
    # Check if soil_type is valid (not 'unknown' or empty)
    if not soil_type or soil_type.lower() == 'unknown':
        return False
    return True


# ── Main predict function ─────────────────────────────────────────────────────
async def predict_crop(image_bytes: bytes, latitude: float, longitude: float) -> dict:
    # Step 1: soil type
    soil_type, soil_conf = predict_soil_from_bytes(image_bytes)
    
    # Validate soil image before proceeding
    if not _validate_soil_image(soil_type, soil_conf):
        raise ValueError(f"Please upload a valid soil image. Detected: {soil_type} (confidence: {soil_conf:.1%})")

    # Step 2 & 3: weather + soil data (run concurrently)
    (temp, humidity, rainfall, location), (ph, organic_carbon) = await asyncio.gather(
        _fetch_weather(latitude, longitude),
        _fetch_soil(latitude, longitude),
    )

    # Step 4: ML prediction (N,P,K fixed as specified)
    N, P, K = 90, 40, 40
    top_crops = _predict_crops(N, P, K, temp, humidity, ph, rainfall)

    crops = []
    for name, confidence in top_crops:
        info = crop_info(name)
        crops.append({
            "name":       name.title(),
            "confidence": round(confidence, 3),
            **info,
        })

    return {
        "location":        location,
        "soil_type":       soil_type.title(),
        "soil_confidence": round(soil_conf, 3),
        "temperature":     round(temp, 1),
        "humidity":        round(humidity, 1),
        "rainfall":        round(rainfall, 1),
        "ph":              round(ph, 2),
        "organic_carbon":  round(organic_carbon, 2),
        "N": N, "P": P, "K": K,
        "crops":           crops,
    }
