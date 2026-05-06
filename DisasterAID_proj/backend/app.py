from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import prediction, chatbot, alerts
import datetime

app = FastAPI(title="DisasterAID AI Backend", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(prediction.router, prefix="/api/predict", tags=["Prediction"])
app.include_router(chatbot.router, prefix="/api/chatbot", tags=["Chatbot"])
app.include_router(alerts.router, prefix="/api/alerts", tags=["Alerts"])

@app.get("/")
def root():
    return {"message": "DisasterAID AI Backend Running", "status": "ok"}

@app.get("/health")
def health():
    return {
        "status": "online",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "version": "2.0.0"
    }