
import os
from pathlib import Path

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

from backend.app.api.research import research_bp
from backend.app.api.chat import chat_bp


def create_app():

    project_root = Path(__file__).resolve().parents[3]
    frontend_dist = project_root / "frontend" / "dist"

    app = Flask(__name__, static_folder=None)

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

    app.register_blueprint(research_bp)
    app.register_blueprint(chat_bp)

    @app.route("/api/health", methods=["GET"])
    def health_check():
        return jsonify({
            "success": True,
            "message": "InvestIQ backend is running.",
            "status": "healthy"
        }), 200

    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def serve_frontend(path):

        if path == "api" or path.startswith("api/"):
            return jsonify({
                "success": False,
                "message": "API endpoint not found."
            }), 404

        requested_file = frontend_dist / path

        if path and requested_file.is_file():
            return send_from_directory(frontend_dist, path)

        index_file = frontend_dist / "index.html"

        if index_file.is_file():
            return send_from_directory(frontend_dist, "index.html")

        return jsonify({
            "success": False,
            "message": "Frontend build not found."
        }), 404

    return app
