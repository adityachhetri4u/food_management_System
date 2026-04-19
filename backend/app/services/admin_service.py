from app.db.pool import get_cursor


def get_admin_stats():
    with get_cursor(dictionary=True) as (_, cursor):
        cursor.execute("SELECT COUNT(*) AS total_orders FROM ORDERS")
        total_orders = cursor.fetchone()["total_orders"]

        cursor.execute(
            """
            SELECT COALESCE(SUM(o.total_amount), 0) AS total_revenue
            FROM ORDERS o
            WHERE o.payment_status = 'SUCCESS'
            """
        )
        total_revenue = float(cursor.fetchone()["total_revenue"])

        cursor.execute("SELECT COUNT(*) AS total_users FROM `USER`")
        total_users = cursor.fetchone()["total_users"]

        cursor.execute("SELECT COUNT(*) AS total_restaurants FROM RESTAURANT")
        total_restaurants = cursor.fetchone()["total_restaurants"]

    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "total_users": total_users,
        "total_restaurants": total_restaurants,
    }


def get_all_orders():
    with get_cursor(dictionary=True) as (_, cursor):
        cursor.execute(
            """
            SELECT o.order_id, o.order_date, o.order_status, o.total_amount,
                   o.payment_status, o.delivery_address,
                   u.user_id, u.full_name, u.username, u.email, u.phone,
                   rx.restaurant_name
            FROM ORDERS o
            INNER JOIN `USER` u ON u.user_id = o.user_id
            LEFT JOIN (
                SELECT od.order_id, MAX(r.restaurant_name) AS restaurant_name
                FROM ORDER_DETAILS od
                INNER JOIN FOOD_ITEM f ON f.food_id = od.food_id
                INNER JOIN RESTAURANT r ON r.restaurant_id = f.restaurant_id
                GROUP BY od.order_id
            ) rx ON rx.order_id = o.order_id
            ORDER BY o.order_date DESC
            """
        )
        return cursor.fetchall()


def get_users():
    with get_cursor(dictionary=True) as (_, cursor):
        cursor.execute(
            "SELECT user_id, full_name, username, email, phone, address, city, state "
            "FROM `USER` ORDER BY user_id DESC"
        )
        return cursor.fetchall()


def get_restaurants_admin():
    with get_cursor(dictionary=True) as (_, cursor):
        cursor.execute(
            "SELECT restaurant_id, restaurant_name, owner_name, phone, email, address, city, "
            "cuisine_type, opening_time, closing_time, avg_rating "
            "FROM RESTAURANT ORDER BY restaurant_name ASC"
        )
        return cursor.fetchall()
