# Meeting Notes Bot

An automated system that joins Google Meet meetings, records audio, transcribes speech, and generates meeting notes using AI.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    DOCKER NETWORK                                │
│                                                                  │
│  ┌────────────────────────┐      ┌────────────────────────┐    │
│  │   CONTAINER 1          │      │   CONTAINER 2          │    │
│  │   MEETING BOT          │      │   ORCHESTRATOR         │    │
│  │                        │      │                        │    │
│  │  • Headless Chrome     │      │  • Orchestrator Agent  │    │
│  │  • Bot Gmail Profile   │ ←──→ │  • Meeting Agent       │    │
│  │  • Audio Capture       │      │  • Notes Agent         │    │
│  │  • Whisper (transcribe)│      │  • Qwen CLI (notes)    │    │
│  │                        │      │                        │    │
│  │  Port: 8001            │      │  Port: 8000            │    │
│  └────────────────────────┘      └────────────────────────┘    │
│              │                            │                      │
│              └──────────┬─────────────────┘                      │
│                         │                                        │
│                ┌────────▼────────┐                              │
│                │ SHARED VOLUME   │                              │
│                │ /data/          │                              │
│                │ ├── audio/      │                              │
│                │ ├── transcripts/│                              │
│                │ └── notes/      │                              │
│                └─────────────────┘                              │
└─────────────────────────────────────────────────────────────────┘
```

## Features

- **Automatic Meeting Join**: Bot joins Google Meet via URL
- **Audio Recording**: Captures meeting audio using FFmpeg + PulseAudio
- **Speech-to-Text**: Transcribes audio using OpenAI Whisper
- **AI Notes Generation**: Creates structured notes using Qwen CLI
- **Multi-Agent System**: Orchestrator coordinates multiple specialized agents
- **Docker Deployment**: Easy deployment with Docker Compose

## Quick Start

### Prerequisites

- Docker & Docker Compose
- A Gmail account for the bot

### Setup

1. **Clone and setup**:
   ```bash
   git clone <your-repo>
   cd meeting-bot
   chmod +x scripts/*.sh
   ./scripts/setup.sh
   ```

2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

3. **First-time Gmail login** (saves Chrome profile):
   ```bash
   ./scripts/first-time-login.sh
   ```

4. **Start the services**:
   ```bash
   docker-compose up -d
   ```

5. **Access the API**:
   - Orchestrator API: http://localhost:8000
   - Meeting Bot API: http://localhost:8001
   - API Docs: http://localhost:8000/docs

## Usage

### Start a Meeting Workflow

```bash
curl -X POST http://localhost:8000/workflow/start \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_url": "https://meet.google.com/abc-xyz-def",
    "bot_name": "Notes Bot"
  }'
```

### Check Workflow Status

```bash
curl http://localhost:8000/workflow/status
```

### Stop Workflow (triggers processing)

```bash
curl -X POST http://localhost:8000/workflow/stop
```

### Get Generated Notes

```bash
curl http://localhost:8000/notes
```

## API Endpoints

### Orchestrator (Port 8000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/workflow/start` | POST | Start complete workflow |
| `/workflow/stop` | POST | Stop and process |
| `/workflow/status` | GET | Get workflow status |
| `/meeting/join` | POST | Join meeting only |
| `/meeting/leave` | POST | Leave meeting |
| `/transcribe` | POST | Transcribe audio |
| `/notes/generate` | POST | Generate notes |
| `/notes` | GET | List notes |
| `/agents` | GET | Agent status |

### Meeting Bot (Port 8001)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/join` | POST | Join meeting |
| `/leave` | POST | Leave meeting |
| `/status` | GET | Bot status |
| `/recording/start` | POST | Start recording |
| `/recording/stop` | POST | Stop recording |
| `/transcribe/sync` | POST | Transcribe audio |
| `/files/audio` | GET | List audio files |
| `/files/transcripts` | GET | List transcripts |

## Project Structure

```
meeting-bot/
├── container1-meeting-bot/     # Meeting Bot Container
│   ├── Dockerfile
│   ├── package.json
│   ├── requirements.txt
│   ├── scripts/
│   │   ├── join_meeting.js     # Puppeteer automation
│   │   ├── audio_capture.py    # FFmpeg recording
│   │   └── transcribe.py       # Whisper transcription
│   ├── api/
│   │   └── server.py           # FastAPI server
│   └── start.sh
│
├── container2-orchestrator/    # Orchestrator Container
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── agents/
│   │   ├── base_agent.py       # Base agent class
│   │   ├── orchestrator.py     # Main orchestrator
│   │   ├── meeting_agent.py    # Meeting control
│   │   └── notes_agent.py      # Qwen CLI integration
│   └── api/
│       └── server.py           # FastAPI server
│
├── shared-data/                # Shared volume
│   ├── audio/
│   ├── transcripts/
│   └── notes/
│
├── docker-compose.yml          # Development
├── docker-compose.prod.yml     # Production
└── nginx/
    └── nginx.conf
```

## Agent System

The system uses a multi-agent architecture:

1. **Orchestrator**: Main controller that coordinates the workflow
2. **MeetingAgent**: Controls the headless browser bot
3. **NotesAgent**: Generates notes using Qwen CLI

### Workflow

```
User Request → Orchestrator
                    │
                    ├→ MeetingAgent: Join meeting
                    │       │
                    │       └→ Bot joins, starts recording
                    │
                    ├→ (Wait for meeting end)
                    │
                    ├→ MeetingAgent: Get recording
                    │       │
                    │       └→ Whisper transcribes audio
                    │
                    └→ NotesAgent: Generate notes
                            │
                            └→ Qwen CLI creates summary
```

## Production Deployment

### Oracle Cloud (Free Tier)

1. Create an Oracle Cloud account
2. Create an ARM64 VM (4 OCPU, 24GB RAM - free tier)
3. Install Docker:
   ```bash
   curl -fsSL https://get.docker.com | sh
   ```
4. Clone and deploy:
   ```bash
   git clone <repo>
   cd meeting-bot
   docker-compose -f docker-compose.prod.yml up -d
   ```

### With SSL (Production)

1. Get SSL certificates (Let's Encrypt)
2. Place in `nginx/ssl/`
3. Uncomment HTTPS server in `nginx/nginx.conf`

## Troubleshooting

### Bot can't join meeting

- Check Chrome profile is saved with Gmail login
- Verify meeting URL format
- Check logs: `docker-compose logs meeting-bot`

### No audio recorded

- Ensure container has `privileged: true`
- Check PulseAudio setup in logs
- Verify FFmpeg is working

### Transcription fails

- Check Whisper model is downloaded
- Verify audio file exists
- Check available memory

### Qwen CLI not working

- Ensure Qwen CLI is installed and logged in
- Check session persistence
- Fallback to basic notes will be used

## License

MIT
