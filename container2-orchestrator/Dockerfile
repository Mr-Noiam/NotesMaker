FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install uv (fast Python package manager)
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:$PATH"

# Create app directory
WORKDIR /app

# Copy Python project files and install
COPY pyproject.toml ./
RUN uv pip install --system -e . || pip install fastapi uvicorn pydantic httpx aiohttp langchain langgraph

# Copy application code
COPY agents/ ./agents/
COPY api/ ./api/

# Create directories
RUN mkdir -p /app/qwen-session /data/audio /data/transcripts /data/notes

# Expose API port
EXPOSE 8000

# Start the orchestrator
CMD ["python3", "api/server.py"]
