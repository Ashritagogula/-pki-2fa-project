# ===== Stage 1: Builder =====
FROM python:3.11-slim AS builder

WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --prefix=/install -r requirements.txt && \
    rm -rf /root/.cache/pip

# ===== Stage 2: Runtime =====
FROM python:3.11-slim

ENV TZ=UTC
WORKDIR /app

# Install cron + timezone data
RUN apt-get update && \
    apt-get install -y cron tzdata && \
    ln -fs /usr/share/zoneinfo/UTC /etc/localtime && \
    dpkg-reconfigure -f noninteractive tzdata && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Copy installed Python packages from builder
COPY --from=builder /install /usr/local
ENV PYTHONPATH=/usr/local/lib/python3.11/site-packages

# Copy application code and config
COPY app ./app
COPY scripts ./scripts
COPY cron/2fa-cron /etc/cron.d/2fa-cron
COPY student_private.pem .
COPY student_public.pem .
COPY instructor_public.pem .

# Configure cron
RUN chmod 0644 /etc/cron.d/2fa-cron && \
    crontab /etc/cron.d/2fa-cron && \
    mkdir -p /data /cron && chmod 755 /data /cron

EXPOSE 8080

# Start cron and FastAPI app
CMD ["/bin/sh", "-c", "cron && uvicorn app.main:app --host 0.0.0.0 --port 8080"]
