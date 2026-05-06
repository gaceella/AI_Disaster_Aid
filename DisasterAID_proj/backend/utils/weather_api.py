import requests
import datetime
import numpy as np

REGION_FAULT_PROXIMITY = {
    'Sindh':            180.0,
    'Punjab':           120.0,
    'KPK':              35.0,
    'Balochistan':      25.0,
    'Gilgit-Baltistan': 15.0,
    'AJK':              20.0,
    'FATA':             30.0,
}

def get_weather_data(lat: float, lon: float) -> dict:
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": [
                "temperature_2m",
                "relative_humidity_2m",
                "precipitation_probability",
                "rain",
                "soil_moisture_1_to_3cm",
            ],
            "daily": [
                "temperature_2m_max",
                "weather_code",
                "precipitation_probability_max",
            ],
            "timezone": "auto",
            "past_days": 1,
            "forecast_days": 1,
        }

        response = requests.get(url, params=params, timeout=8)
        data = response.json()

        hourly = data.get("hourly", {})

        rain_values = hourly.get("rain", [])
        rain_values = [v for v in rain_values if v is not None]
        rainfall_mm = round(sum(rain_values), 2) if rain_values else 0.0

        humidity_values = hourly.get("relative_humidity_2m", [])
        humidity_values = [v for v in humidity_values if v is not None]
        humidity = round(float(np.mean(humidity_values)), 1) if humidity_values else 65.0

        temp_values = hourly.get("temperature_2m", [])
        temp_values = [v for v in temp_values if v is not None]
        temperature = round(float(np.mean(temp_values)), 1) if temp_values else 30.0

        soil_values = hourly.get("soil_moisture_1_to_3cm", [])
        soil_values = [v for v in soil_values if v is not None]
        soil_moisture = round(float(np.mean(soil_values)), 3) if soil_values else 0.3

        precip_prob_values = hourly.get("precipitation_probability", [])
        precip_prob_values = [v for v in precip_prob_values if v is not None]
        precip_prob = round(float(np.mean(precip_prob_values)), 1) if precip_prob_values else 0.0

        river_level = estimate_river_level(rainfall_mm, humidity)

        return {
            "temperature_c": temperature,
            "humidity_pct": humidity,
            "rainfall_mm": rainfall_mm,
            "soil_moisture": soil_moisture,
            "river_level_m": river_level,
            "precipitation_probability_pct": precip_prob,
            "description": get_weather_description(rainfall_mm, temperature),
            "source": "Open-Meteo (free, no key)"
        }

    except Exception as e:
        print(f"Open-Meteo fetch error: {e}")
        return get_fallback_weather_data()

def estimate_river_level(rainfall_mm: float, humidity: float) -> float:
    base = 2.0
    rain_contribution = (rainfall_mm / 400.0) * 10.0
    humidity_contribution = (humidity / 100.0) * 2.0
    return round(min(base + rain_contribution + humidity_contribution, 15.0), 2)

def get_weather_description(rainfall_mm: float, temperature: float) -> str:
    if rainfall_mm > 100:
        return "heavy rain"
    elif rainfall_mm > 30:
        return "moderate rain"
    elif rainfall_mm > 5:
        return "light rain"
    elif temperature > 40:
        return "hot and dry"
    else:
        return "clear"

def get_fallback_weather_data() -> dict:
    return {
        "temperature_c": 32.0,
        "humidity_pct": 65.0,
        "rainfall_mm": 40.0,
        "soil_moisture": 0.3,
        "river_level_m": 4.5,
        "precipitation_probability_pct": 30.0,
        "description": "data unavailable (using defaults)",
        "source": "fallback"
    }

def get_usgs_earthquake_data(lat: float, lon: float, region: str) -> dict:
    try:
        end_date = datetime.datetime.utcnow()
        start_date = end_date - datetime.timedelta(days=30)

        url = "https://earthquake.usgs.gov/fdsnws/event/1/query"
        params = {
            "format": "geojson",
            "latitude": lat,
            "longitude": lon,
            "maxradiuskm": 300,
            "minmagnitude": 2.0,
            "starttime": start_date.strftime("%Y-%m-%d"),
            "endtime": end_date.strftime("%Y-%m-%d"),
            "orderby": "magnitude"
        }

        response = requests.get(url, params=params, timeout=8)
        data = response.json()
        features = data.get("features", [])

        previous_quakes = len(features)

        if features:
            top = features[0]
            magnitude = top["properties"].get("mag", 2.0)
            depth_km = top["geometry"]["coordinates"][2]
        else:
            magnitude = 2.0
            depth_km = 100.0

        fault_proximity = REGION_FAULT_PROXIMITY.get(region, 100.0)

        return {
            "magnitude": round(float(magnitude), 2),
            "depth_km": round(float(depth_km), 1),
            "fault_proximity_km": fault_proximity,
            "previous_quakes_30d": previous_quakes,
            "source": "USGS (free, no key)"
        }

    except Exception as e:
        print(f"USGS fetch error: {e}")
        return get_fallback_earthquake_data(region)

def get_fallback_earthquake_data(region: str) -> dict:
    return {
        "magnitude": 2.5,
        "depth_km": 80.0,
        "fault_proximity_km": REGION_FAULT_PROXIMITY.get(region, 100.0),
        "previous_quakes_30d": 2,
        "source": "fallback"
    }