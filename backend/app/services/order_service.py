from app.db.pool import transaction_cursor, get_cursor
from app.utils.errors import ApiError


def _extract_food_id(item):
    food_id = item.get("food_id", item.get("food_item_id"))
    if food_id is None:
        raise ApiError("Each item requires food_id", 400)
    return int(food_id)


def place_order(payload):
    user_id = payload.get("user_id")
    restaurant_id = payload.get("restaurant_id")
    delivery_address = payload.get("delivery_address", "")
    items = payload.get("items", [])

    if not user_id or not restaurant_id or not items:
        raise ApiError("user_id, restaurant_id and items are required", 400)

    for item in items:
        if int(item.get("quantity", 0)) <= 0:
            raise ApiError("Item quantity must be greater than zero", 400)

    food_ids = [_extract_food_id(item) for item in items]
    quantity_map = {_extract_food_id(item): int(item["quantity"]) for item in items}

    placeholders = ", ".join(["%s"] * len(food_ids))

    with transaction_cursor(dictionary=True) as (_, cursor):
        cursor.execute(
            f"""
            SELECT food_id, restaurant_id, food_name, price, availability
            FROM FOOD_ITEM
            WHERE food_id IN ({placeholders})
            FOR UPDATE
            """,
            tuple(food_ids),
        )
        selected_items = cursor.fetchall()

        if len(selected_items) != len(food_ids):
            raise ApiError("One or more food items were not found", 404)

        total_amount = 0.0
        tax_amount = 0.0
        delivery_charge = 0.0
        order_detail_rows = []

        for row in selected_items:
            if int(row["restaurant_id"]) != int(restaurant_id):
                raise ApiError("All items must belong to the same restaurant", 400)

            if int(row.get("availability", 1)) == 0:
                raise ApiError(f"Item unavailable: {row['food_name']}", 409)

            quantity = quantity_map[row["food_id"]]
            unit_price = float(row["price"])
            subtotal = quantity * unit_price
            total_amount += subtotal

            order_detail_rows.append((row["food_id"], quantity, unit_price, subtotal))

        cursor.execute(
            """
            INSERT INTO ORDERS
            (order_date, order_status, total_amount, tax_amount, delivery_charge, payment_status, delivery_address, user_id)
            VALUES (NOW(), %s, %s, %s, %s, %s, %s, %s)
            """,
            ("PENDING", total_amount, tax_amount, delivery_charge, "PENDING", delivery_address, user_id),
        )
        order_id = cursor.lastrowid

        for food_id, quantity, unit_price, subtotal in order_detail_rows:
            cursor.execute(
                """
                INSERT INTO ORDER_DETAILS (order_id, food_id, quantity, unit_price, subtotal)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (order_id, food_id, quantity, unit_price, subtotal),
            )

    return {"order_id": order_id, "total_amount": total_amount, "status": "PENDING"}


def get_orders_by_user(user_id):
    with get_cursor(dictionary=True) as (_, cursor):
        cursor.execute(
            """
            SELECT o.order_id, o.user_id, o.order_date,
                   o.order_status, o.total_amount, o.tax_amount, o.delivery_charge,
                   o.payment_status, o.delivery_address,
                   rx.restaurant_name
            FROM ORDERS o
            LEFT JOIN (
                SELECT od.order_id, MAX(r.restaurant_name) AS restaurant_name
                FROM ORDER_DETAILS od
                INNER JOIN FOOD_ITEM f ON f.food_id = od.food_id
                INNER JOIN RESTAURANT r ON r.restaurant_id = f.restaurant_id
                GROUP BY od.order_id
            ) rx ON rx.order_id = o.order_id
            WHERE o.user_id = %s
            ORDER BY o.order_date DESC
            """,
            (user_id,),
        )
        orders = cursor.fetchall()

        if not orders:
            return []

        order_ids = [row["order_id"] for row in orders]
        placeholders = ", ".join(["%s"] * len(order_ids))

        cursor.execute(
            f"""
            SELECT od.order_id, od.food_id, od.food_id AS food_item_id,
                   f.food_name, f.food_name AS item_name,
                   od.quantity, od.unit_price, od.subtotal
            FROM ORDER_DETAILS od
            INNER JOIN FOOD_ITEM f ON f.food_id = od.food_id
            WHERE od.order_id IN ({placeholders})
            ORDER BY od.order_id DESC
            """,
            tuple(order_ids),
        )
        details = cursor.fetchall()

    details_by_order = {}
    for item in details:
        details_by_order.setdefault(item["order_id"], []).append(item)

    for order in orders:
        order["items"] = details_by_order.get(order["order_id"], [])

    return orders
