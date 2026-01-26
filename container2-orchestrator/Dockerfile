FROM python:3.11-slim

# Create app directory
WORKDIR /app

# Install Python dependencies directly (lightweight, no torch)
RUN pip install --no-cache-dir \
    fastapi \
    uvicorn \
    pydantic \
    httpx \
    aiohttp \
    aiofiles \
    python-multipart \
    python-dotenv \
    pyyaml

# Copy application code
COPY agents/ ./agents/
COPY api/ ./api/

# Create directories
RUN mkdir -p /data/audio /data/transcripts /data/notes

# Environment
ENV DATA_DIR=/data
ENV PYTHONUNBUFFERED=1

# Expose API port
EXPOSE 8000

# Start the orchestrator
CMD ["python3", "-m", "uvicorn", "api.server:app", "--host", "0.0.0.0", "--port", "8000"]
