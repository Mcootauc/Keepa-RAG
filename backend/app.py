import os

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy

# Initialize extensions
db = SQLAlchemy()
jwt = JWTManager()


def create_app(config=None):
    app = Flask(__name__)

    # Load configuration
    app.config.from_object("config.Config")
    if config:
        app.config.update(config)

    # Configure database
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///basilboys.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Configure JWT
    app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "dev-secret-key")
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600  # 1 hour

    # Initialize extensions with app
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)

    # Import and register blueprints
    from routes.auth import auth_bp
    from routes.chat import chat_bp
    from routes.keepa import keepa_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(chat_bp, url_prefix="/api/chat")
    app.register_blueprint(keepa_bp, url_prefix="/api/keepa")

    # Create database tables
    with app.app_context():
        db.create_all()

    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return {
            "error": "Not Found",
            "message": "The requested URL was not found on the server.",
        }, 404

    @app.errorhandler(500)
    def internal_error(error):
        return {
            "error": "Internal Server Error",
            "message": "An unexpected error occurred.",
        }, 500

    @app.errorhandler(400)
    def bad_request_error(error):
        return {
            "error": "Bad Request",
            "message": error.description or "Invalid request received.",
        }, 400

    @app.route("/")
    def index():
        return {"message": "Welcome to BasilBoys Chat API!"}

    return app


if __name__ == "__main__":
    app = create_app()
    host = os.environ.get("FLASK_RUN_HOST", "0.0.0.0")
    port = int(os.environ.get("FLASK_RUN_PORT", 5000))
    app.run(
        host=host,
        port=port,
        debug=os.environ.get("FLASK_DEBUG", "True").lower() == "true",
    )
