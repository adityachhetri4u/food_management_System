from flask import Blueprint
from app.controllers.order_controller import create_order, list_orders_by_user
from app.middleware.auth import jwt_required

order_bp = Blueprint("order", __name__)


order_bp.post("/orders")(jwt_required()(create_order))
order_bp.get("/orders/<int:user_id>")(jwt_required()(list_orders_by_user))
