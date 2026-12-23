FROM python:3.13-slim

ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION PORT=8080

WORKDIR /srv
COPY app/hostwatch.py .

USER 10001
EXPOSE 8080

HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8080/healthz')"]

CMD ["python", "hostwatch.py"]
