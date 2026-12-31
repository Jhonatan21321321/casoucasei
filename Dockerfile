FROM python:3.11-slim AS tailwind-builder
WORKDIR /app
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
RUN ARCH=$(uname -m) && \
    if [ "$ARCH" = "aarch64" ]; then TW_ARCH="arm64"; else TW_ARCH="x64"; fi && \
    curl -sLo /usr/local/bin/tailwindcss https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.1/tailwindcss-linux-$TW_ARCH && \
    chmod +x /usr/local/bin/tailwindcss

COPY . /app/
RUN mkdir -p /app/static/css && \
    echo "@tailwind base; @tailwind components; @tailwind utilities;" > /app/static/css/input.css && \
    tailwindcss -i /app/static/css/input.css -o /app/static/css/output.css --minify

FROM python:3.11-slim
WORKDIR /app

RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/
COPY --from=tailwind-builder /app/static/css /app/static/css

RUN python manage.py collectstatic --noinput || true

ARG APP_UID=1000
ARG APP_GID=1000

RUN groupadd -g ${APP_GID} appgroup && \
    useradd -l -u ${APP_UID} -g appgroup -m appuser && \
    mkdir -p /app/media && \
    chown -R appuser:appgroup /app

USER appuser

EXPOSE 2020

ENTRYPOINT ["./entrypoint.sh"]
CMD ["gunicorn", "casoucasei.wsgi:application", "--bind", "0.0.0.0:2020"]
