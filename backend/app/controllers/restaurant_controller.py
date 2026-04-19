from flask import request
from app.services.restaurant_service import get_restaurants, get_foods


def list_restaurants():
    restaurants = get_restaurants()
    return {"success": True, "data": restaurants}, 200


def list_foods():
    foods = get_foods(request.args)
    return {"success": True, "data": foods}, 200
