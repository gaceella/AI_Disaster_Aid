from fastapi import APIRouter
from pydantic import BaseModel
import datetime

router = APIRouter()

HIGH_RISK_REGIONS = {
    "flood": ["Sindh", "Punjab", "KPK"],
    "earthquake": ["Balochistan", "KPK", "Gilgit-Baltistan", "AJK", "FATA"]
}

class AlertRequest(BaseModel):
    region: str
    disaster_type: str

@router.post("/check")
def check_alert(data: AlertRequest):
    region = data.region
    dtype = data.disaster_type.lower()
    timestamp = datetime.datetime.now().isoformat()

    risk_regions = HIGH_RISK_REGIONS.get(dtype, [])
    is_alert = region in risk_regions

    severity = "HIGH" if is_alert else "LOW"

    messages = {
        "flood": {
            "HIGH": f"⚠️ FLOOD ALERT: {region} is in a high flood-risk zone. Monitor river levels. Be ready to evacuate.",
            "LOW": f"✅ {region} is currently at low flood risk. Stay informed."
        },
        "earthquake": {
            "HIGH": f"⚠️ SEISMIC ALERT: {region} lies on active fault lines. Prepare emergency kit. Know exit routes.",
            "LOW": f"✅ {region} shows low seismic activity currently."
        }
    }

    message = messages.get(dtype, {}).get(severity, "Stay safe and monitor local authorities.")

    return {
        "region": region,
        "disaster_type": dtype,
        "alert_active": is_alert,
        "severity": severity,
        "message": message,
        "timestamp": timestamp,
        "emergency_number": "1122",
        "ndma_helpline": "051-9246133"
    }

@router.get("/active")
def get_all_active_alerts():
    alerts = []
    for dtype, regions in HIGH_RISK_REGIONS.items():
        for region in regions:
            alerts.append({
                "region": region,
                "disaster_type": dtype,
                "severity": "HIGH",
                "message": f"Active {dtype} risk in {region}"
            })
    return {"active_alerts": alerts, "count": len(alerts)}