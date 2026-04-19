from flask import Blueprint
from app.controllers.payment_controller import create_payment
from app.middleware.auth import jwt_required

payment_bp = Blueprint("payment", __name__)


payment_bp.post("/payments")(jwt_required()(create_payment))
