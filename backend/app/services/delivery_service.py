from app.db.pool import transaction_cursor
from app.utils.errors import ApiError


ALLOWED_DELIVERY_STATUS = {"ASSIGNED", "PICKED_UP", "ON_THE_WAY", "DELIVERED", "CANCELLED"}


def assign_delivery(payload):
    order_id = payload.get("order_id")
    delivery_person_name = payload.get("delivery_person_name", payload.get("delivery_person_id"))
    delivery_phone = payload.get("delivery_phone", "")

    if not order_id or not delivery_person_name:
        raise ApiError("order_id and delivery_person_name are required", 400)

    with transaction_cursor(dictionary=True) as (_, cursor):
        cursor.execute("SELECT order_id FROM ORDERS WHERE order_id = %s FOR UPDATE", (order_id,))
        order = cursor.fetchone()
        if not order:
            raise ApiError("Order not found", 404)

        cursor.execute(
            """
            SELECT order_detail_id
            FROM ORDER_DETAILS
            WHERE order_id = %s
            FOR UPDATE
            """,
            (order_id,),
        )
        order_details = cursor.fetchall()

        if not order_details:
            raise ApiError("No order details found for this order", 404)

        delivery_id = None

        for detail in order_details:
            order_detail_id = detail["order_detail_id"]
            cursor.execute(
                "SELECT delivery_id FROM DELIVERY WHERE order_detail_id = %s FOR UPDATE",
                (order_detail_id,),
            )
            existing_delivery = cursor.fetchone()

            if existing_delivery:
                cursor.execute(
                    """
                    UPDATE DELIVERY
                    SET delivery_person_name = %s, delivery_phone = %s, delivery_status = %s, pickup_time = NOW()
                    WHERE order_detail_id = %s
                    """,
                    (delivery_person_name, delivery_phone, "ASSIGNED", order_detail_id),
                )
                delivery_id = existing_delivery["delivery_id"]
            else:
                cursor.execute(
                    """
                    INSERT INTO DELIVERY
                    (delivery_person_name, delivery_phone, delivery_status, pickup_time, order_detail_id)
                    VALUES (%s, %s, %s, NOW(), %s)
                    """,
                    (delivery_person_name, delivery_phone, "ASSIGNED", order_detail_id),
                )
                if delivery_id is None:
                    delivery_id = cursor.lastrowid

    return {"delivery_id": delivery_id, "order_id": order_id, "delivery_status": "ASSIGNED"}


def update_delivery_status(order_id, status):
    if status not in ALLOWED_DELIVERY_STATUS:
        raise ApiError("Invalid delivery status", 400)

    with transaction_cursor(dictionary=True) as (_, cursor):
        cursor.execute(
            """
            SELECT order_detail_id
            FROM ORDER_DETAILS
            WHERE order_id = %s
            FOR UPDATE
            """,
            (order_id,),
        )
        order_details = cursor.fetchall()

        if not order_details:
            raise ApiError("Order details not found for order", 404)

        updated_rows = 0
        for detail in order_details:
            order_detail_id = detail["order_detail_id"]
            cursor.execute(
                "SELECT delivery_id FROM DELIVERY WHERE order_detail_id = %s FOR UPDATE",
                (order_detail_id,),
            )
            delivery = cursor.fetchone()
            if not delivery:
                continue

            if status == "DELIVERED":
                cursor.execute(
                    """
                    UPDATE DELIVERY
                    SET delivery_status = %s, delivered_time = NOW()
                    WHERE order_detail_id = %s
                    """,
                    (status, order_detail_id),
                )
            else:
                cursor.execute(
                    "UPDATE DELIVERY SET delivery_status = %s WHERE order_detail_id = %s",
                    (status, order_detail_id),
                )
            updated_rows += 1

        if updated_rows == 0:
            raise ApiError("Delivery entry not found for order", 404)

    return {"order_id": order_id, "delivery_status": status}
