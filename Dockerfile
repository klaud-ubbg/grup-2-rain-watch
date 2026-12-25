FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

ENV PORT=8080
CMD ["sh", "-c", "gunicorn --bind :$PORT --workers 1 --threads 8 app:app"]
