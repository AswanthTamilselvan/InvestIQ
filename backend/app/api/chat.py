
from flask import Blueprint, current_app, jsonify, request

from backend.app.services.chatbot import InvestIQChatbot


chat_bp = Blueprint(
    "chat",
    __name__,
    url_prefix="/api"
)


def get_chatbot():

    # Reuse one chatbot instance for all requests handled by this app.
    chatbot = current_app.extensions.get("investiq_chatbot")

    if chatbot is None:

        chatbot = InvestIQChatbot()

        current_app.extensions["investiq_chatbot"] = chatbot

    return chatbot


@chat_bp.route("/chat", methods=["POST"])
def chat_with_investiq():

    request_data = request.get_json(silent=True)

    if not isinstance(request_data, dict):
        return jsonify({
            "success": False,
            "message": "Request must contain valid JSON."
        }), 400

    question = request_data.get("question")

    if not isinstance(question, str) or not question.strip():
        return jsonify({
            "success": False,
            "message": "Please provide a valid question."
        }), 400

    session_id = request_data.get("session_id", "default")

    if not isinstance(session_id, str) or not session_id.strip():
        return jsonify({
            "success": False,
            "message": "Please provide a valid session ID."
        }), 400

    try:

        chatbot = get_chatbot()

        response = chatbot.chat(
            question=question.strip(),
            session_id=session_id.strip()
        )

        if not isinstance(response, str) or not response.strip():
            return jsonify({
                "success": False,
                "message": "The chatbot returned an empty response."
            }), 500

        return jsonify({
            "success": True,
            "session_id": session_id.strip(),
            "question": question.strip(),
            "response": response
        }), 200

    except Exception:
        current_app.logger.exception(
            "InvestIQ chatbot API failed."
        )

        return jsonify({
            "success": False,
            "message": "Unable to process the chatbot request."
        }), 500
