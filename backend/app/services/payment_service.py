from app.db.pool import transaction_cursor
from app.utils.errors import ApiError
import uuid


def process_payment(payload):
    order_id = payload.get("order_id")
    user_id = payload.get("user_id")
    amount = payload.get("amount")
    payment_mode = payload.get("payment_mode", payload.get("payment_method", "CARD"))

    if not order_id or not user_id:
        raise ApiError("order_id and user_id are required", 400)

    with transaction_cursor(dictionary=True) as (_, cursor):
        cursor.execute(
            """
            SELECT order_id, user_id, total_amount, order_status, payment_status
            FROM ORDERS
            WHERE order_id = %s
            FOR UPDATE
            """,
            (order_id,),
        )
        order = cursor.fetchone()

        if not order:
            raise ApiError("Order not found", 404)

        if int(order["user_id"]) != int(user_id):
            raise ApiError("Order does not belong to this user", 403)

        if order.get("payment_status") == "SUCCESS":
            raise ApiError("Order already paid", 409)

        if amount is not None and float(amount) < float(order["total_amount"]):
            raise ApiError("Insufficient payment amount", 400)

        transaction_id = payload.get("transaction_id", str(uuid.uuid4()))

        cursor.execute(
            """
            INSERT INTO PAYMENT (transaction_id, payment_mode, payment_status, payment_date, order_id)
            VALUES (%s, %s, %s, NOW(), %s)
            """,
            (transaction_id, payment_mode, "SUCCESS", order_id),
        )
        payment_id = cursor.lastrowid

        cursor.execute(
            "UPDATE ORDERS SET payment_status = %s, order_status = %s WHERE order_id = %s",
            ("SUCCESS", "CONFIRMED", order_id),
        )

    return {
        "payment_id": payment_id,
        "order_id": order_id,
        "transaction_id": transaction_id,
        "status": "SUCCESS",
    }
