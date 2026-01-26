FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PUPPETEER_SKIP_CHROMIUM_DOWNLOAD=true
ENV PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium-browser

# Install system dependencies
RUN apt-get update && apt-get install -y \
    chromium-browser \
    chromium-chromedriver \
    pulseaudio \
    ffmpeg \
    xvfb \
    x11vnc \
    fluxbox \
    python3 \
    python3-pip \
    python3-venv \
    curl \
    wget \
    git \
    alsa-utils \
    libasound2-dev \
    && rm -rf /var/lib/apt/lists/*

# Install NodeSource repository and Node.js 18.x (required for puppeteer)
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - && \
    apt-get install -y nodejs

# Install uv (fast Python package manager)
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:$PATH"

# Create app directory
WORKDIR /app

# Copy package files and install Node dependencies
COPY package.json package-lock.json* ./
RUN npm install

# Copy Python project files
COPY pyproject.toml ./
RUN uv pip install --system -e . || pip3 install fastapi uvicorn pydantic openai-whisper torch numpy

# Copy application code
COPY scripts/ ./scripts/
COPY api/ ./api/

# Create directories for data
RUN mkdir -p /app/profile /data/audio /data/transcripts /data/notes

# Set up PulseAudio
RUN mkdir -p /root/.config/pulse
COPY pulse-client.conf /root/.config/pulse/client.conf

# Expose API port
EXPOSE 8001

# Start script
COPY start.sh /app/start.sh
RUN chmod +x /app/start.sh

CMD ["/app/start.sh"]
