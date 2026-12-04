FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN python -m pip install -r requirements.txt

COPY . .

RUN mkdir -p /data /model-cache

ENV APP_DATA_DIR=/data
ENV HF_HOME=/model-cache

EXPOSE 8000 8001 8501

CMD ["uvicorn", "main:app", \
     "--host", "0.0.0.0", "--port", "8000"]