from flask import Blueprint
from app.controllers.restaurant_controller import list_restaurants, list_foods

restaurant_bp = Blueprint("restaurant", __name__)


restaurant_bp.get("/restaurants")(list_restaurants)
restaurant_bp.get("/foods")(list_foods)
