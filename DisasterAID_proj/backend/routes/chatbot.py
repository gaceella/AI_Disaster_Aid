from fastapi import APIRouter
from pydantic import BaseModel
from backend.chatbot_data.responses import CHATBOT_TREE

router = APIRouter()

class ChatRequest(BaseModel):
    option_path: list[str]

@router.get("/menu")
def get_main_menu():
    return {
        "message": "Welcome to DisasterAID AI Assistant. Choose a topic:",
        "options": list(CHATBOT_TREE.keys())
    }

@router.post("/respond")
def get_response(data: ChatRequest):
    current = CHATBOT_TREE
    path = data.option_path

    for step in path:
        if step not in current:
            return {
                "message": "Option not found. Returning to main menu.",
                "options": list(CHATBOT_TREE.keys()),
                "is_leaf": False
            }
        current = current[step]

    if isinstance(current, str):
        return {
            "message": current,
            "options": [],
            "is_leaf": True
        }
    elif isinstance(current, dict):
        return {
            "message": f"You selected: {path[-1]}. Choose a sub-topic:",
            "options": list(current.keys()),
            "is_leaf": False
        }

    return {"message": "Unknown state.", "options": [], "is_leaf": True}