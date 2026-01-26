FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PUPPETEER_SKIP_CHROMIUM_DOWNLOAD=true
ENV PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium
ENV DATA_DIR=/data
ENV PYTHONUNBUFFERED=1

# Install system dependencies with Chromium from Debian repos (not snap)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    gnupg \
    ca-certificates \
    pulseaudio \
    ffmpeg \
    xvfb \
    python3 \
    python3-pip \
    curl \
    wget \
    unzip \
    alsa-utils \
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libatspi2.0-0 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxkbcommon0 \
    libxrandr2 \
    xdg-utils \
    && rm -rf /var/lib/apt/lists/*

# Install Chromium from Playwright's CDN (works reliably in Docker)
RUN curl -LO https://playwright.azureedge.net/builds/chromium/1140/chromium-linux.zip && \
    mkdir -p /opt/chromium && \
    unzip chromium-linux.zip -d /opt/chromium && \
    rm chromium-linux.zip && \
    ln -s /opt/chromium/chrome-linux/chrome /usr/bin/chromium && \
    chmod +x /opt/chromium/chrome-linux/chrome

ENV PUPPETEER_EXECUTABLE_PATH=/opt/chromium/chrome-linux/chrome

# Install Node.js 18.x
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - && \
    apt-get install -y --no-install-recommends nodejs && \
    rm -rf /var/lib/apt/lists/*

# Install whisper.cpp (lightweight, no torch needed)
RUN apt-get update && apt-get install -y --no-install-recommends build-essential git cmake && \
    git clone --depth 1 https://github.com/ggerganov/whisper.cpp.git /opt/whisper.cpp && \
    cd /opt/whisper.cpp && \
    cmake -B build && \
    cmake --build build --config Release -j$(nproc) && \
    bash models/download-ggml-model.sh base.en && \
    apt-get purge -y build-essential git cmake && \
    apt-get autoremove -y && \
    rm -rf /var/lib/apt/lists/*
ENV PATH="/opt/whisper.cpp/build/bin:$PATH"
ENV WHISPER_CPP_PATH="/opt/whisper.cpp"

# Create app directory
WORKDIR /app

# Copy package files and install Node dependencies
COPY package.json ./
RUN npm install --omit=dev && npm cache clean --force

# Install Python dependencies (lightweight - no torch!)
RUN pip3 install --no-cache-dir fastapi uvicorn pydantic aiofiles python-multipart pydub numpy python-dotenv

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
