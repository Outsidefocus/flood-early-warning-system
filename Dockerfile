FROM python:3.11-slim

# Install system dependencies for geospatial libraries
RUN apt-get update && apt-get install -y \
    gdal-bin \
    libgdal-dev \
    libgeos-dev \
    libproj-dev \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/data/dem /app/data/waterways

# Run as non-root user
RUN useradd -m -u 1000 flooduser && chown -R flooduser:flooduser /app
USER flooduser

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]