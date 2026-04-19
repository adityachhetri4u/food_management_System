from flask import request
from app.services.delivery_service import assign_delivery, update_delivery_status


def assign_delivery_person():
    result = assign_delivery(request.json or {})
    return {"success": True, "data": result}, 201


def set_delivery_status(order_id):
    payload = request.json or {}
    result = update_delivery_status(order_id, payload.get("delivery_status", ""))
    return {"success": True, "data": result}, 200
