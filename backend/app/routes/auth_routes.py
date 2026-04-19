from flask import Blueprint
from app.controllers.auth_controller import register, login, refresh

auth_bp = Blueprint("auth", __name__)


auth_bp.post("/register")(register)
auth_bp.post("/login")(login)
auth_bp.post("/refresh")(refresh)
