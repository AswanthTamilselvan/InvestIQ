
# Stage 1: Build React frontend
FROM node:22-alpine AS frontend-build

WORKDIR /app

COPY frontend/package*.json ./frontend/

RUN cd frontend && npm ci

COPY frontend ./frontend

RUN cd frontend && npm run build


# Stage 2: Run Python Flask backend
FROM python:3.14-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend

COPY --from=frontend-build /app/frontend/dist ./frontend/dist

EXPOSE 10000

CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-10000} backend.run:app"]
