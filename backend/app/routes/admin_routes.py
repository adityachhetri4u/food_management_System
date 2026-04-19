from flask import Blueprint
from app.controllers.admin_controller import stats, all_orders, all_users, all_restaurants
from app.middleware.auth import jwt_required

admin_bp = Blueprint("admin", __name__)


admin_bp.get("/stats")(jwt_required(["ADMIN"])(stats))
admin_bp.get("/orders")(jwt_required(["ADMIN"])(all_orders))
admin_bp.get("/users")(jwt_required(["ADMIN"])(all_users))
admin_bp.get("/restaurants")(jwt_required(["ADMIN"])(all_restaurants))
