# ============================================================
# Dockerfile — NoteKeeper Django Application
# ============================================================
# Build:  docker build -t notekeeper .
# Run:    docker run -p 8000:8000 --env-file .env notekeeper
# ============================================================

# ---- Stage 1: base image ----
FROM python:3.11-slim AS base

# Prevent Python from writing .pyc files and buffer stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Create a non-root user for security
RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser

# Set working directory
WORKDIR /app

# ---- Stage 2: install dependencies ----
# Copy only requirements first to leverage Docker layer caching.
# If requirements.txt hasn't changed, this layer is reused on rebuilds.
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
 && pip install --no-cache-dir -r requirements.txt

# ---- Stage 3: copy application code ----
COPY . .

# Collect static files so Whitenoise can serve them without runserver
# SECRET_KEY and STATICFILES_STORAGE are only used at build time
RUN SECRET_KEY="build-time-only-not-a-real-secret" \
    STATICFILES_STORAGE="whitenoise.storage.CompressedManifestStaticFilesStorage" \
    python manage.py collectstatic --noinput

# Change ownership of the app directory to the non-root user
RUN chown -R appuser:appgroup /app

# Switch to the non-root user
USER appuser

# ---- Expose port ----
EXPOSE 8000

# ---- Health check ----
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/login/')" || exit 1

# ---- Entrypoint ----
# Gunicorn is the production WSGI server.
# Workers = 2 * CPU cores + 1 is the standard recommendation.
# Adjust --workers based on your server's CPU count.
CMD ["gunicorn", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--timeout", "120", \
     "--access-logfile", "-", \
     "--error-logfile", "-", \
     "notes_project.wsgi:application"]
