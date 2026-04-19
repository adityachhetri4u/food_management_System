from flask import Flask
from flask_cors import CORS

from .config import Config
from .db.pool import init_db_pool
from .utils.errors import register_error_handlers
from .routes.auth_routes import auth_bp
from .routes.restaurant_routes import restaurant_bp
from .routes.order_routes import order_bp
from .routes.payment_routes import payment_bp
from .routes.admin_routes import admin_bp
from .routes.delivery_routes import delivery_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app, resources={r"/api/*": {"origins": "*"}})

    init_db_pool(app)
    register_error_handlers(app)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(restaurant_bp, url_prefix="/api")
    app.register_blueprint(order_bp, url_prefix="/api")
    app.register_blueprint(payment_bp, url_prefix="/api")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(delivery_bp, url_prefix="/api/delivery")

    @app.get("/api/health")
    def health_check():
        return {"success": True, "message": "Food Management System API is running"}

    return app
