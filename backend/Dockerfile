FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p uploads/avatars

EXPOSE 8000

# Run migrations then start the server
CMD until alembic upgrade head; do echo "DB not ready, retrying in 3s..."; sleep 3; done && uvicorn app.main:app --host 0.0.0.0 --port 8000
