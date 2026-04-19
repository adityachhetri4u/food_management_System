from app.services.admin_service import get_admin_stats, get_all_orders, get_users, get_restaurants_admin


def stats():
    return {"success": True, "data": get_admin_stats()}, 200


def all_orders():
    return {"success": True, "data": get_all_orders()}, 200


def all_users():
    return {"success": True, "data": get_users()}, 200


def all_restaurants():
    return {"success": True, "data": get_restaurants_admin()}, 200
