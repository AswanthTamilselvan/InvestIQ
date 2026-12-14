import os
from flask import Flask, jsonify
from flask_cors import CORS

from backend.app.api.research import research_bp
from backend.app.api.chat import chat_bp


def create_app():

    app = Flask(__name__)

    allowed_origins = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173"
    )

    allowed_origins = [
        origin.strip()
        for origin in allowed_origins.split(",")
        if origin.strip()
    ]

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": allowed_origins
            }
        }
    )

    # Register API routes.
    app.register_blueprint(research_bp)
    app.register_blueprint(chat_bp)

    @app.route("/api/health", methods=["GET"])
    def health_check():

        return jsonify({
            "success": True,
            "message": "InvestIQ backend is running.",
            "status": "healthy"
        }), 200

    return app
