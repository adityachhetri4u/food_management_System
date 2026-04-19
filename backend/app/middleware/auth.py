from functools import wraps
from flask import request, g
import jwt

from app.utils.errors import ApiError
from app.utils.security import decode_access_token


def jwt_required(roles=None):
    roles = roles or []

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                raise ApiError("Missing Bearer token", 401)

            token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = decode_access_token(token)
            except jwt.ExpiredSignatureError:
                raise ApiError("Access token expired", 401)
            except jwt.InvalidTokenError:
                raise ApiError("Invalid access token", 401)

            if payload.get("type") != "access":
                raise ApiError("Invalid access token type", 401)

            user_role = payload.get("role", "USER")
            if roles and user_role not in roles:
                raise ApiError("Forbidden", 403)

            g.current_user = {
                "user_id": payload.get("user_id"),
                "email": payload.get("email"),
                "role": user_role,
            }
            return fn(*args, **kwargs)

        return wrapper

    return decorator
