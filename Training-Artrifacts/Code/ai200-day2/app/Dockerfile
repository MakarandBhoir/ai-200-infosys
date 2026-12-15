# Day 2 demo image. The app listens on port 8080, so you set the same port as the
# Container Apps target port and the Kubernetes containerPort.
ARG BASE_IMAGE=python:3.12-slim
FROM ${BASE_IMAGE}

ARG GIT_SHA=local
ENV GIT_SHA=${GIT_SHA} \
    APP_VERSION=2.0.0 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 8080
# One worker with threads: the break/fix switches are shared inside that one process.
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "1", "--threads", "16", "--access-logfile", "-", "app:app"]
