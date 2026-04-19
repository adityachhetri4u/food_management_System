from flask import Blueprint
from app.controllers.delivery_controller import assign_delivery_person, set_delivery_status
from app.middleware.auth import jwt_required

delivery_bp = Blueprint("delivery", __name__)


delivery_bp.post("/assign")(jwt_required(["ADMIN"])(assign_delivery_person))
delivery_bp.patch("/<int:order_id>/status")(jwt_required(["ADMIN"])(set_delivery_status))
