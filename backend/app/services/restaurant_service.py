from app.db.pool import get_cursor


def get_restaurants():
    with get_cursor(dictionary=True) as (_, cursor):
        cursor.execute(
            """
            SELECT r.restaurant_id, r.restaurant_name, r.cuisine_type, r.avg_rating
            FROM RESTAURANT r
            ORDER BY r.restaurant_name ASC
            """
        )
        return cursor.fetchall()


def get_foods(filters):
    restaurant_id = filters.get("restaurant_id")
    category = filters.get("category")
    food_type = filters.get("food_type")
    is_veg = filters.get("is_veg")

    sql = (
        "SELECT f.food_id, f.food_id AS food_item_id, f.restaurant_id, r.restaurant_name, "
        "f.food_name, f.food_name AS item_name, f.description, f.category, f.price, "
        "f.food_type, f.availability, f.availability AS is_available, "
        "CASE WHEN UPPER(REPLACE(f.food_type, '_', '-')) = 'VEG' THEN 1 ELSE 0 END AS is_veg "
        "FROM FOOD_ITEM f "
        "INNER JOIN RESTAURANT r ON r.restaurant_id = f.restaurant_id "
        "WHERE 1=1"
    )
    params = []

    if restaurant_id:
        sql += " AND f.restaurant_id = %s"
        params.append(restaurant_id)

    if category:
        sql += " AND f.category = %s"
        params.append(category)

    if food_type:
        sql += " AND UPPER(REPLACE(f.food_type, '_', '-')) = UPPER(REPLACE(%s, '_', '-'))"
        params.append(food_type)
    elif str(is_veg) in ("0", "1"):
        veg_value = "VEG" if str(is_veg) == "1" else "NON-VEG"
        sql += " AND UPPER(REPLACE(f.food_type, '_', '-')) = %s"
        params.append(veg_value)

    sql += " ORDER BY f.food_name ASC"

    with get_cursor(dictionary=True) as (_, cursor):
        cursor.execute(sql, tuple(params))
        return cursor.fetchall()
