from flask import request, g
from app.services.order_service import place_order, get_orders_by_user
from app.utils.errors import ApiError


def create_order():
    payload = request.json or {}
    payload["user_id"] = g.current_user["user_id"]
    result = place_order(payload)
    return {"success": True, "data": result}, 201


def list_orders_by_user(user_id):
    if g.current_user["role"] != "ADMIN" and int(g.current_user["user_id"]) != int(user_id):
        raise ApiError("Forbidden", 403)
    orders = get_orders_by_user(user_id)
    return {"success": True, "data": orders}, 200
