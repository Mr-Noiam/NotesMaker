# Notes Maker - Usage Guide

## Quick Start

### 1. Start Everything (Recommended)
```bash
python start.py
```
This will:
- Check if Docker is running
- Start the containers if needed
- Open the UI in your browser at http://localhost:3000

### 2. Manual Start

#### Start Containers
```bash
docker-compose up -d
```

#### Open UI
Simply open `ui/index.html` in your browser, or serve it:
```bash
cd ui && python -m http.server 3000
```
Then open http://localhost:3000

---

## Docker Commands

### Start Containers
```bash
docker-compose up -d
```

### Stop Containers
```bash
docker-compose down
```

### View Logs
```bash
# All containers
docker-compose logs -f

# Specific container
docker logs -f orchestrator
docker logs -f meeting-bot
```

### Restart Containers
```bash
docker-compose restart
```

### Rebuild Images (after code changes)
```bash
docker-compose build
docker-compose up -d
```

---

## Using the System

### Via UI (Recommended)

1. Open http://localhost:3000 (or `ui/index.html`)
2. Paste your Google Meet URL
3. Click "Start Workflow"
4. The bot will:
   - Join the meeting
   - Start recording audio
   - Wait for meeting to end (or click "Stop & Process")
   - Transcribe the audio
   - Generate meeting notes

### Via API (Command Line)

#### Start a Workflow
```bash
curl -X POST http://localhost:8000/workflow/start \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_url": "https://meet.google.com/xxx-xxxx-xxx",
    "bot_name": "Notes Bot"
  }'
```

#### Check Status
```bash
curl http://localhost:8000/workflow/status
```

#### Stop Workflow (Leave & Process)
```bash
curl -X POST http://localhost:8000/workflow/stop
```

#### List Generated Notes
```bash
curl http://localhost:8000/notes
```

#### Get Note Content
```bash
curl http://localhost:8000/notes/notes_20260126_120000.md
```

---

## API Endpoints

### Orchestrator (Port 8000)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/agents` | Agent status |
| POST | `/workflow/start` | Start full workflow |
| POST | `/workflow/stop` | Stop and process |
| GET | `/workflow/status` | Get workflow status |
| POST | `/meeting/join` | Join meeting only |
| POST | `/meeting/leave` | Leave meeting |
| GET | `/notes` | List notes |
| GET | `/notes/{filename}` | Get note content |

### Meeting Bot (Port 8001)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/status` | Bot status |
| POST | `/join` | Join meeting |
| POST | `/leave` | Leave meeting |
| POST | `/recording/start` | Start recording |
| POST | `/recording/stop` | Stop recording |
| GET | `/files/audio` | List audio files |
| GET | `/files/transcripts` | List transcripts |

---

## Output Files

All files are stored in `shared-data/`:

```
shared-data/
├── audio/           # Recorded audio (WAV files)
├── transcripts/     # Transcribed text
└── notes/           # Generated meeting notes (Markdown)
```

---

## Troubleshooting

### Containers won't start
```bash
# Check Docker status
docker info

# Check for port conflicts
netstat -an | findstr "8000 8001"

# View container logs
docker logs meeting-bot
docker logs orchestrator
```

### Bot can't join meeting
- Make sure the Google Meet URL is correct
- Check if Chrome profile needs Google login setup
- View meeting-bot logs: `docker logs -f meeting-bot`

### No audio recorded
- Check PulseAudio setup in logs
- Make sure meeting has audio
- Check `shared-data/audio/` for files

### Transcription fails
- Check whisper.cpp installation in container
- View logs: `docker logs meeting-bot`
- Ensure audio file exists and has content

---

## First-Time Setup (Google Login)

For the bot to join meetings, you may need to set up a Chrome profile with Google login:

1. Stop containers: `docker-compose down`
2. Run interactively:
   ```bash
   docker run -it --rm \
     -v ./data/chrome-profile:/app/profile \
     -e DISPLAY=:99 \
     --privileged \
     notesmaker-meetingbot:latest bash
   ```
3. Inside container, start X and Chrome:
   ```bash
   Xvfb :99 -screen 0 1920x1080x24 &
   export DISPLAY=:99
   chromium-browser --user-data-dir=/app/profile
   ```
4. Login to Google account
5. Exit and restart containers

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                        UI (Port 3000)                    │
│                     (HTML/JS Browser)                    │
└─────────────────────────┬───────────────────────────────┘
                          │ HTTP
┌─────────────────────────▼───────────────────────────────┐
│                 Orchestrator (Port 8000)                 │
│                   - Workflow Control                     │
│                   - Notes Generation                     │
└─────────────────────────┬───────────────────────────────┘
                          │ HTTP
┌─────────────────────────▼───────────────────────────────┐
│                  Meeting Bot (Port 8001)                 │
│                   - Chrome + Puppeteer                   │
│                   - Audio Capture                        │
│                   - Transcription                        │
└─────────────────────────────────────────────────────────┘
```
