FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SPLASH_ENV=production \
    SPLASH_DATABASE_PATH=/data/splash.sqlite3 \
    HOST=0.0.0.0

RUN groupadd --system splash && useradd --system --gid splash --home-dir /app splash
WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir .

RUN mkdir -p /data && chown -R splash:splash /app /data
USER splash

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"

CMD ["python", "-m", "splash_swimming_pool_location_and_safety_hub"]
