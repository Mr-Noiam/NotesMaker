FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PUPPETEER_SKIP_CHROMIUM_DOWNLOAD=true
ENV PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium-browser
ENV DATA_DIR=/data
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    chromium-browser \
    pulseaudio \
    ffmpeg \
    xvfb \
    python3 \
    python3-pip \
    curl \
    alsa-utils \
    && rm -rf /var/lib/apt/lists/*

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
