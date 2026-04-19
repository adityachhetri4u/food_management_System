import bcrypt
import jwt
from datetime import datetime, timezone
from flask import current_app


def hash_password(raw_password):
    return bcrypt.hashpw(raw_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(raw_password, hashed_password):
    return bcrypt.checkpw(raw_password.encode("utf-8"), hashed_password.encode("utf-8"))


def create_access_token(payload):
    now = datetime.now(tz=timezone.utc)
    token_payload = {
        **payload,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + current_app.config["JWT_ACCESS_EXPIRES"]).timestamp()),
    }
    return jwt.encode(token_payload, current_app.config["JWT_ACCESS_SECRET"], algorithm="HS256")


def create_refresh_token(payload):
    now = datetime.now(tz=timezone.utc)
    token_payload = {
        **payload,
        "type": "refresh",
        "iat": int(now.timestamp()),
        "exp": int((now + current_app.config["JWT_REFRESH_EXPIRES"]).timestamp()),
    }
    return jwt.encode(token_payload, current_app.config["JWT_REFRESH_SECRET"], algorithm="HS256")


def decode_access_token(token):
    return jwt.decode(token, current_app.config["JWT_ACCESS_SECRET"], algorithms=["HS256"])


def decode_refresh_token(token):
    return jwt.decode(token, current_app.config["JWT_REFRESH_SECRET"], algorithms=["HS256"])
