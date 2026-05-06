from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import pickle
import numpy as np
import os
from backend.utils.weather_api import get_weather_data, get_usgs_earthquake_data

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(BASE_DIR, 'models', 'flood_model.pkl'), 'rb') as f:
    flood_data = pickle.load(f)
flood_model = flood_data['model']
flood_encoder = flood_data['label_encoder']

with open(os.path.join(BASE_DIR, 'models', 'earthquake_model.pkl'), 'rb') as f:
    quake_data = pickle.load(f)
quake_model = quake_data['model']
quake_encoder = quake_data['label_encoder']

REGION_COORDS = {
    'Sindh':            (25.8943, 68.5247),
    'Punjab':           (31.1704, 72.7097),
    'KPK':              (34.9526, 72.3311),
    'Balochistan':      (28.4907, 65.0958),
    'Gilgit-Baltistan': (35.8026, 74.9874),
    'AJK':              (33.9260, 73.7800),
    'FATA':             (33.0000, 70.0000),
}

REGION_FAULT_PROXIMITY = {
    'Sindh':            180.0,
    'Punjab':           120.0,
    'KPK':              35.0,
    'Balochistan':      25.0,
    'Gilgit-Baltistan': 15.0,
    'AJK':              20.0,
    'FATA':             30.0,
}

class RegionRequest(BaseModel):
    region: str

class FullAssessmentRequest(BaseModel):
    region: str

@router.post("/flood")
def predict_flood(data: RegionRequest):
    region = data.region
    if region not in REGION_COORDS:
        raise HTTPException(status_code=400, detail=f"Unknown region: {region}")

    lat, lon = REGION_COORDS[region]
    weather = get_weather_data(lat, lon)

    known_regions = list(flood_encoder.classes_)
    region_enc = flood_encoder.transform([region])[0] if region in known_regions else 0

    features = np.array([[
        region_enc,
        weather['rainfall_mm'],
        weather['river_level_m'],
        weather['temperature_c'],
        weather['humidity_pct'],
        weather['soil_moisture']
    ]])

    prediction = flood_model.predict(features)[0]
    probability = flood_model.predict_proba(features)[0][1]
    risk_level = "HIGH" if probability > 0.7 else "MEDIUM" if probability > 0.4 else "LOW"

    return {
        "region": region,
        "flood_risk": bool(prediction),
        "risk_level": risk_level,
        "probability": round(float(probability), 3),
        "fetched_data": weather,
        "recommendation": get_flood_recommendation(risk_level)
    }

@router.post("/earthquake")
def predict_earthquake(data: RegionRequest):
    region = data.region
    if region not in REGION_COORDS:
        raise HTTPException(status_code=400, detail=f"Unknown region: {region}")

    lat, lon = REGION_COORDS[region]
    seismic = get_usgs_earthquake_data(lat, lon, region)

    known_regions = list(quake_encoder.classes_)
    region_enc = quake_encoder.transform([region])[0] if region in known_regions else 0

    features = np.array([[
        region_enc,
        seismic['magnitude'],
        seismic['depth_km'],
        lat,
        lon,
        seismic['fault_proximity_km'],
        seismic['previous_quakes_30d']
    ]])

    prediction = quake_model.predict(features)[0]
    probability = quake_model.predict_proba(features)[0][1]
    risk_level = "HIGH" if probability > 0.7 else "MEDIUM" if probability > 0.4 else "LOW"

    return {
        "region": region,
        "earthquake_risk": bool(prediction),
        "risk_level": risk_level,
        "probability": round(float(probability), 3),
        "fetched_data": seismic,
        "recommendation": get_quake_recommendation(risk_level)
    }

@router.post("/full")
def full_assessment(data: FullAssessmentRequest):
    region = data.region
    flood_result = predict_flood(RegionRequest(region=region))
    quake_result = predict_earthquake(RegionRequest(region=region))

    overall = "LOW"
    if flood_result["risk_level"] == "HIGH" or quake_result["risk_level"] == "HIGH":
        overall = "HIGH"
    elif flood_result["risk_level"] == "MEDIUM" or quake_result["risk_level"] == "MEDIUM":
        overall = "MEDIUM"

    return {
        "region": region,
        "overall_risk": overall,
        "flood": flood_result,
        "earthquake": quake_result
    }

@router.get("/regions")
def get_regions():
    return {"regions": list(REGION_COORDS.keys())}

def get_flood_recommendation(level):
    recs = {
        "HIGH":   "EVACUATE IMMEDIATELY. Move to high ground. Call 1122.",
        "MEDIUM": "Stay alert. Prepare emergency bag. Monitor NDMA alerts.",
        "LOW":    "No immediate risk. Stay informed via local news."
    }
    return recs.get(level, "Stay safe.")

def get_quake_recommendation(level):
    recs = {
        "HIGH":   "HIGH RISK ZONE. Avoid old buildings. Keep emergency kit ready.",
        "MEDIUM": "Moderate risk. Secure heavy furniture. Know your exit routes.",
        "LOW":    "Low seismic activity. Normal precautions apply."
    }
    return recs.get(level, "Stay safe.")