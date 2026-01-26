#!/bin/bash
set -e

echo "Starting Meeting Bot Container..."

# Start Xvfb (Virtual Display)
echo "Starting Xvfb..."
Xvfb :99 -screen 0 1920x1080x24 &
export DISPLAY=:99

# Wait for Xvfb to start
sleep 2

# Start PulseAudio in system mode
echo "Starting PulseAudio..."
pulseaudio -D --exit-idle-time=-1 --system --disallow-exit || pulseaudio --start --exit-idle-time=-1 || true

# Wait for PulseAudio
sleep 2

# Set up virtual audio sink for Chrome to output to
echo "Setting up virtual audio devices..."
pactl load-module module-null-sink sink_name=chrome_output sink_properties=device.description="Chrome_Output" || true

# Set chrome_output as the default sink (Chrome will output here)
pactl set-default-sink chrome_output || true

# Create a monitor source that we can record from
# This captures everything that goes to chrome_output
pactl set-default-source chrome_output.monitor || true

echo "Audio setup complete:"
echo "  - Chrome outputs to: chrome_output sink"
echo "  - Recording from: chrome_output.monitor"

# List audio devices for debugging
echo "Available sinks:"
pactl list sinks short || true
echo "Available sources:"
pactl list sources short || true

# Start the API server
echo "Starting API server on port 8001..."
cd /app
python3 api/server.py
