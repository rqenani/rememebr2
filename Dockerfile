# ---- build stage (frontend) ----
FROM node:20-bullseye AS fe
WORKDIR /app
COPY frontend ./frontend
WORKDIR /app/frontend
RUN npm ci || npm install
RUN npm run build

# ---- runtime stage (backend) ----
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /app

# System deps for uvicorn + building packages
RUN apt-get update && apt-get install -y --no-install-recommends     build-essential     && rm -rf /var/lib/apt/lists/*

# Copy backend and install requirements
COPY backend ./backend
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy frontend build into backend/static
COPY --from=fe /app/frontend/dist/ ./backend/static/

EXPOSE 8000
CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000"]
