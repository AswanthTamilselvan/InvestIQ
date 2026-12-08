
# InvestIQ – Phase 4: Flask Backend API Development

## 1. Overview

Phase 4 integrates the InvestIQ financial research engine and
Research Chatbot with a Flask REST API.

The API provides HTTP endpoints that allow a frontend application
to communicate with the backend.

## 2. Objectives

- Configure a Flask application.
- Create REST API endpoints.
- Integrate Phase 2 financial research functionality.
- Integrate Phase 3 research chatbot.
- Support chatbot session identifiers.
- Implement request validation.
- Handle API errors safely.
- Create automated API tests.

## 3. Technologies Used

- Python
- Flask
- Flask-CORS
- Pytest
- Yahoo Finance (through the existing financial data provider)
- Existing Phase 2 and Phase 3 modules

## 4. Project Structure

backend/
    app/
        api/
            __init__.py
            research.py
            chat.py
        financial/
        providers/
        services/
    scripts/
        test_api.py
    run.py

## 5. Flask Application

The Flask application is created using a factory function:

create_app()

The application configures CORS and registers the API blueprints.

The development server is started using:

python -m backend.run

Default local address:

http://127.0.0.1:5000

## 6. API Endpoints

### 6.1 Health Check

Method: GET

Endpoint:

/api/health

Purpose:

Checks whether the InvestIQ backend is running.

Successful response:

{
    "success": true,
    "message": "InvestIQ backend is running.",
    "status": "healthy"
}

HTTP status: 200

### 6.2 Company Financial Research

Method: POST

Endpoint:

/api/research

Request:

{
    "symbol": "RELIANCE.NS"
}

Purpose:

Connects the Flask API to the Phase 2 financial research engine
through generate_financial_report().

The response contains the financial research result, including
available financial metrics and the generated report.

Possible HTTP status codes:

- 200: Research successful.
- 400: Invalid JSON or missing stock symbol.
- 422: Financial research returned an unsuccessful result.
- 500: Unexpected internal error.

### 6.3 Research Chatbot

Method: POST

Endpoint:

/api/chat

Request:

{
    "question": "What is the difference between revenue and profit?",
    "session_id": "test_user_1"
}

Purpose:

Connects the Flask API to the Phase 3 InvestIQChatbot.

The API passes the question and session identifier to the chatbot.

The response contains:

- Success status
- Session identifier
- User question
- Chatbot response

Possible HTTP status codes:

- 200: Chatbot request processed.
- 400: Invalid JSON, missing question, or invalid session ID.
- 500: Unexpected chatbot API error.

## 7. Conversation Sessions

The chatbot API accepts a session_id to identify a conversation.

Example:

test_user_1

A follow-up request using the same session identifier can access
that conversation's existing context.

Different session identifiers maintain separate conversations.

Current limitation:

Conversation memory is managed by the existing Phase 3 chatbot
inside the running application process. It is not persistent
across server restarts.

Database-backed persistent conversations are not implemented
in Phase 4.

## 8. Request Validation

The API validates:

- JSON request format.
- Stock symbol presence and type.
- Chatbot question presence and type.
- Session identifier presence and type.
- Financial engine response format.
- Chatbot response format.

Invalid requests receive appropriate HTTP error responses.

## 9. Error Handling

Unexpected exceptions are logged through Flask's application
logger.

The API returns generic error messages rather than exposing
internal exception details to clients.

## 10. Automated Testing

Test file:

backend/scripts/test_api.py

Run:

python -m pytest backend/scripts/test_api.py -v

Final test result:

12 passed, 0 failed.

The tests cover:

- Health endpoint.
- Successful financial research request.
- Missing stock symbol.
- Invalid JSON.
- Financial research failure.
- Successful chatbot request.
- Missing chatbot question.
- Invalid session identifier.
- Chatbot invalid JSON.
- Chatbot internal exception.
- Unexpected research exception.
- Unexpected research response.

External service calls are mocked in the automated API tests.

## 11. Manual Integration Testing

The following integrations were manually verified:

1. Health endpoint returned a healthy status.
2. Financial research API successfully generated a
   RELIANCE.NS report.
3. Chatbot API successfully answered a financial question.
4. Follow-up questions worked within the same session.
5. Separate session identifiers maintained separate
   conversation contexts.

## 12. Known Limitations

- Flask development server is used for local development.
- No production deployment has been completed in this phase.
- No authentication or authorization is implemented.
- No database-backed user accounts are implemented.
- Conversation persistence across server restarts is not implemented.
- API rate limiting is not implemented.
- API request logging and monitoring are limited to
  the current Flask logging configuration.

## 13. Phase 4 Completion Summary

Phase 4 successfully provides a Flask REST API for InvestIQ.

The API connects the Phase 2 financial research engine and
Phase 3 chatbot to HTTP endpoints.

Automated API testing confirms 12 passing tests.

The backend API is now ready for the next development phase:
React frontend integration.

