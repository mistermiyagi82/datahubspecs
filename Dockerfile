# Build stage for frontend
FROM node:18-alpine AS frontend-builder

WORKDIR /app/frontend

# Copy frontend files
COPY frontend/package*.json ./
RUN npm ci

COPY frontend . .

# Build frontend
RUN npm run build

# Runtime stage
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy Python dependencies
COPY pyproject.toml ./
COPY src ./src

# Copy built frontend from builder
COPY --from=frontend-builder /app/frontend/dist ./src/static

# Install Python dependencies
RUN pip install --no-cache-dir -e .

# Set environment variables
ENV SERVER_HOST=0.0.0.0
ENV SERVER_PORT=5000
ENV DATABASE_URL=postgresql://user:password@postgres:5432/datahub
ENV PYTHONUNBUFFERED=1

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:5000/health')" || exit 1

# Run the server
CMD ["python", "-m", "src.server"]
