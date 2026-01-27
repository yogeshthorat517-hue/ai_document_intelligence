FROM python:3.10

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --default-timeout=300 --retries 10 --no-cache-dir -r requirements.txt
COPY . .

# 👇 ADD backend to PYTHONPATH
ENV PYTHONPATH=/app/backend
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
