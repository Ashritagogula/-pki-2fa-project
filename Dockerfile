# ---------- Stage 1: Builder ----------
FROM python:3.11-slim AS builder

WORKDIR /app

COPY requirements.txt .
RUN pip install --prefix=/install --no-cache-dir -r requirements.txt


# ---------- Stage 2: Runtime ----------
FROM python:3.11-slim AS runtime

ENV TZ=UTC
WORKDIR /app

# Install cron + timezone data
RUN apt-get update && apt-get install -y --no-install-recommends \
    cron \
    tzdata \
  && rm -rf /var/lib/apt/lists/*

# Configure timezone to UTC
RUN ln -snf /usr/share/zoneinfo/UTC /etc/localtime && echo "UTC" > /etc/timezone

# Copy installed Python packages from builder
COPY --from=builder /install /usr/local

# Copy entire project (app/, scripts/, cron/, keys, etc.)
COPY . /app

# Install cron job (cron/2fa-cron must have LF endings)
COPY cron/2fa-cron /etc/cron.d/2fa-cron
RUN chmod 0644 /etc/cron.d/2fa-cron

# Create volume directories for seed + cron output
RUN mkdir -p /data /cron && chmod 755 /data /cron

EXPOSE 8080

# -------- FIXED LINE BELOW --------
# Start cron service AND FastAPI app correctly
CMD ["sh", "-c", "cron && uvicorn app.main:app --host 0.0.0.0 --port 8080"]
