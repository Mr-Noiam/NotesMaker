#!/bin/bash
set -e

echo "Starting Meeting Bot Container..."

# Start Xvfb (Virtual Display)
echo "Starting Xvfb..."
Xvfb :99 -screen 0 1920x1080x24 &
export DISPLAY=:99

# Wait for Xvfb to start
sleep 2

# Start PulseAudio
echo "Starting PulseAudio..."
pulseaudio --start --exit-idle-time=-1 || true

# Set up virtual audio sink
pactl load-module module-null-sink sink_name=virtual_speaker sink_properties=device.description=VirtualSpeaker || true
pactl set-default-sink virtual_speaker || true

# Create monitor for the virtual sink (to capture audio)
pactl load-module module-loopback source=virtual_speaker.monitor || true

echo "Virtual display and audio configured"

# Start the API server
echo "Starting API server on port 8001..."
cd /app
python3 api/server.py
