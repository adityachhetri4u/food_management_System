from app.db.pool import get_cursor
from app.utils.errors import ApiError
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
    decode_refresh_token,
)


def _get_user_columns(cursor):
    cursor.execute("SHOW COLUMNS FROM `USER`")
    rows = cursor.fetchall()
    return {row["Field"]: row for row in rows}


def _resolve_password_column(user_columns):
    if "password_hash" in user_columns:
        return "password_hash"
    if "password" in user_columns:
        return "password"
    raise ApiError("USER table must contain password_hash or password column", 500)


def _is_required_column(column_meta):
    return column_meta["Null"] == "NO" and column_meta["Default"] is None and column_meta["Extra"] == ""


def _verify_stored_password(input_password, stored_password):
    if not stored_password:
        return False

    # Backward compatibility: support legacy plain-text rows while bcrypt is used for new writes.
    if isinstance(stored_password, str) and stored_password.startswith("$2"):
        return verify_password(input_password, stored_password)
    return input_password == stored_password


def register_user(payload):
    full_name = payload.get("full_name", "").strip()
    username = payload.get("username", "").strip()
    email = payload.get("email", "").strip().lower()
    phone = payload.get("phone", "").strip()
    password = payload.get("password", "")
    role = payload.get("role", "USER")
    address = payload.get("address")
    city = payload.get("city")
    state = payload.get("state")

    with get_cursor(dictionary=True) as (conn, cursor):
        user_columns_map = _get_user_columns(cursor)
        password_column = _resolve_password_column(user_columns_map)

        if not full_name or not email or not password:
            raise ApiError("full_name, email and password are required", 400)

        if "username" in user_columns_map and _is_required_column(user_columns_map["username"]) and not username:
            raise ApiError("username is required", 400)

        if "phone" in user_columns_map and _is_required_column(user_columns_map["phone"]) and not phone:
            raise ApiError("phone is required", 400)

        cursor.execute("SELECT user_id FROM `USER` WHERE email = %s", (email,))
        existing_user = cursor.fetchone()
        if existing_user:
            raise ApiError("Email already registered", 409)

        if "username" in user_columns_map and username:
            cursor.execute("SELECT user_id FROM `USER` WHERE username = %s", (username,))
            existing_username = cursor.fetchone()
            if existing_username:
                raise ApiError("Username already taken", 409)

        password_hash = hash_password(password)
        insert_columns = ["full_name", "email", password_column]
        insert_values = [full_name, email, password_hash]
        placeholders = ["%s", "%s", "%s"]

        if "username" in user_columns_map and username:
            insert_columns.append("username")
            insert_values.append(username)
            placeholders.append("%s")

        if "phone" in user_columns_map and phone:
            insert_columns.append("phone")
            insert_values.append(phone)
            placeholders.append("%s")

        if "address" in user_columns_map and address is not None:
            insert_columns.append("address")
            insert_values.append(address)
            placeholders.append("%s")

        if "city" in user_columns_map and city is not None:
            insert_columns.append("city")
            insert_values.append(city)
            placeholders.append("%s")

        if "state" in user_columns_map and state is not None:
            insert_columns.append("state")
            insert_values.append(state)
            placeholders.append("%s")

        if "role" in user_columns_map:
            insert_columns.append("role")
            insert_values.append(role)
            placeholders.append("%s")

        created_at_expr = ""
        if "created_at" in user_columns_map:
            insert_columns.append("created_at")
            created_at_expr = ", NOW()"

        cursor.execute(
            f"""
            INSERT INTO `USER` ({", ".join(insert_columns)})
            VALUES ({", ".join(placeholders)}{created_at_expr})
            """,
            tuple(insert_values),
        )
        conn.commit()
        user_id = cursor.lastrowid

    access_token = create_access_token({"user_id": user_id, "email": email, "role": role})
    refresh_token = create_refresh_token({"user_id": user_id, "email": email, "role": role})

    return {
        "user": {
            "user_id": user_id,
            "full_name": full_name,
            "username": username or None,
            "email": email,
            "phone": phone or None,
            "role": role,
        },
        "access_token": access_token,
        "refresh_token": refresh_token,
    }


def login_user(payload):
    email = payload.get("email", "").strip().lower()
    password = payload.get("password", "")

    if not email or not password:
        raise ApiError("email and password are required", 400)

    with get_cursor(dictionary=True) as (_, cursor):
        user_columns_map = _get_user_columns(cursor)
        password_column = _resolve_password_column(user_columns_map)
        role_select = "role" if "role" in user_columns_map else "'USER' AS role"
        username_select = "username" if "username" in user_columns_map else "NULL AS username"
        phone_select = "phone" if "phone" in user_columns_map else "NULL AS phone"

        cursor.execute(
            f"SELECT user_id, full_name, {username_select}, email, {phone_select}, {password_column} AS password_value, {role_select} FROM `USER` WHERE email = %s",
            (email,),
        )
        user = cursor.fetchone()

    if not user or not _verify_stored_password(password, user["password_value"]):
        raise ApiError("Invalid email or password", 401)

    access_token = create_access_token(
        {"user_id": user["user_id"], "email": user["email"], "role": user.get("role", "USER")}
    )
    refresh_token = create_refresh_token(
        {"user_id": user["user_id"], "email": user["email"], "role": user.get("role", "USER")}
    )

    return {
        "user": {
            "user_id": user["user_id"],
            "full_name": user["full_name"],
            "username": user.get("username"),
            "email": user["email"],
            "phone": user.get("phone"),
            "role": user.get("role", "USER"),
        },
        "access_token": access_token,
        "refresh_token": refresh_token,
    }


def refresh_access_token(payload):
    token = payload.get("refresh_token", "")
    if not token:
        raise ApiError("refresh_token is required", 400)

    try:
        decoded = decode_refresh_token(token)
    except Exception as exc:
        raise ApiError("Invalid or expired refresh token", 401) from exc

    if decoded.get("type") != "refresh":
        raise ApiError("Invalid token type", 401)

    access_token = create_access_token(
        {"user_id": decoded["user_id"], "email": decoded["email"], "role": decoded.get("role", "USER")}
    )

    return {"access_token": access_token}
