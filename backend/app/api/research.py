
from flask import Blueprint, current_app, jsonify, request

from backend.app.financial.ai_interpreter import (
    generate_financial_report
)


research_bp = Blueprint(
    "research",
    __name__,
    url_prefix="/api"
)


@research_bp.route("/research", methods=["POST"])
def research_company():

    request_data = request.get_json(silent=True)

    if not isinstance(request_data, dict):
        return jsonify({
            "success": False,
            "message": "Request must contain valid JSON."
        }), 400

    symbol = request_data.get("symbol")

    if not isinstance(symbol, str) or not symbol.strip():
        return jsonify({
            "success": False,
            "message": "Please provide a valid stock symbol."
        }), 400

    symbol = symbol.strip().upper()

    try:

        result = generate_financial_report(symbol)

        if not isinstance(result, dict):
            return jsonify({
                "success": False,
                "message": "Unexpected response from financial research engine."
            }), 500

        if not result.get("success"):
            return jsonify(result), 422

        return jsonify(result), 200

    except Exception:

        current_app.logger.exception(
            "InvestIQ research API failed."
        )

        return jsonify({
            "success": False,
            "message": "Unable to generate the financial research report."
        }), 500
