from flask import request, g
from app.services.payment_service import process_payment


def create_payment():
    payload = request.json or {}
    payload["user_id"] = g.current_user["user_id"]
    result = process_payment(payload)
    return {"success": True, "data": result}, 201
