from flask import request
from app.services.auth_service import register_user, login_user, refresh_access_token


def register():
    result = register_user(request.json or {})
    return {"success": True, "data": result}, 201


def login():
    result = login_user(request.json or {})
    return {"success": True, "data": result}, 200


def refresh():
    result = refresh_access_token(request.json or {})
    return {"success": True, "data": result}, 200
