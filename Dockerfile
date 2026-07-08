# ---- Gym Management System Docker Image ----
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Prevent Python from writing .pyc files & buffer stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency file first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

# Create data directory for the SQLite database volume
RUN mkdir -p /app/data

# Create a non-root user for security and give it ownership of the app dir
RUN useradd -m gymuser && chown -R gymuser:gymuser /app
USER gymuser

# Expose Flask/Gunicorn port
EXPOSE 5000

# Environment variables (override at runtime as needed)
ENV SECRET_KEY=change-this-secret-key
ENV ADMIN_USERNAME=admin
ENV ADMIN_PASSWORD=admin123

# Run with gunicorn in production
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
