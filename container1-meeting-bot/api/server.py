#!/usr/bin/env python3
"""
Meeting Bot API Server
Exposes endpoints to control the meeting bot from Container 2 (Orchestrator)
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import subprocess
import asyncio
import os
import signal
import json
from datetime import datetime
from pathlib import Path

# Import local modules
import sys
sys.path.append('/app/scripts')
from audio_capture import AudioCapture
from transcribe import Transcriber, TranscriptionService

app = FastAPI(
    title="Meeting Bot API",
    description="API to control the Google Meet bot",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
class BotState:
    def __init__(self):
        self.bot_process = None
        self.meeting_url = None
        self.meeting_id = None
        self.is_in_meeting = False
        self.audio_capture = AudioCapture()
        self.transcription_service = TranscriptionService(model_size="base")
        self.start_time = None

state = BotState()


# Request/Response Models
class JoinMeetingRequest(BaseModel):
    meeting_url: str
    bot_name: Optional[str] = "Notes Bot"
    meeting_id: Optional[str] = None

class TranscribeRequest(BaseModel):
    audio_file: str
    language: Optional[str] = "en"

class StatusResponse(BaseModel):
    is_in_meeting: bool
    meeting_url: Optional[str]
    meeting_id: Optional[str]
    is_recording: bool
    duration: Optional[float]


# API Endpoints

@app.get("/")
async def root():
    return {"service": "Meeting Bot", "status": "running"}


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "bot_state": {
            "in_meeting": state.is_in_meeting,
            "recording": state.audio_capture.is_recording
        }
    }


@app.get("/status")
async def get_status():
    """Get current bot status"""
    audio_status = state.audio_capture.get_status()

    return {
        "is_in_meeting": state.is_in_meeting,
        "meeting_url": state.meeting_url,
        "meeting_id": state.meeting_id,
        "is_recording": audio_status.get("is_recording", False),
        "recording_duration": audio_status.get("duration"),
        "current_audio_file": audio_status.get("current_file"),
        "start_time": state.start_time.isoformat() if state.start_time else None
    }


@app.post("/join")
async def join_meeting(request: JoinMeetingRequest, background_tasks: BackgroundTasks):
    """Join a Google Meet meeting"""
    if state.is_in_meeting:
        raise HTTPException(status_code=400, detail="Already in a meeting")

    # Generate meeting ID if not provided
    meeting_id = request.meeting_id or datetime.now().strftime("%Y%m%d_%H%M%S")

    # Start the bot process
    try:
        cmd = [
            "node",
            "/app/scripts/join_meeting.js",
            request.meeting_url
        ]

        state.bot_process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            env={**os.environ, "BOT_NAME": request.bot_name}
        )

        state.meeting_url = request.meeting_url
        state.meeting_id = meeting_id
        state.is_in_meeting = True
        state.start_time = datetime.now()

        # Start audio recording after a delay
        background_tasks.add_task(start_recording_delayed, meeting_id)

        return {
            "success": True,
            "message": "Bot joining meeting",
            "meeting_id": meeting_id,
            "pid": state.bot_process.pid
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def start_recording_delayed(meeting_id: str, delay: int = 10):
    """Start recording after bot joins meeting"""
    await asyncio.sleep(delay)
    if state.is_in_meeting:
        state.audio_capture.start_recording(meeting_id)


@app.post("/leave")
async def leave_meeting():
    """Leave the current meeting"""
    if not state.is_in_meeting:
        raise HTTPException(status_code=400, detail="Not in a meeting")

    results = {}

    # Stop audio recording first
    if state.audio_capture.is_recording:
        audio_result = state.audio_capture.stop_recording()
        results["audio"] = audio_result

    # Kill the bot process
    if state.bot_process:
        try:
            state.bot_process.terminate()
            state.bot_process.wait(timeout=10)
        except:
            state.bot_process.kill()

        state.bot_process = None

    state.is_in_meeting = False
    meeting_id = state.meeting_id
    state.meeting_url = None
    state.meeting_id = None
    state.start_time = None

    results["success"] = True
    results["message"] = "Left meeting"
    results["meeting_id"] = meeting_id

    return results


@app.post("/recording/start")
async def start_recording(meeting_id: Optional[str] = None):
    """Manually start audio recording"""
    meeting_id = meeting_id or state.meeting_id or datetime.now().strftime("%Y%m%d_%H%M%S")
    result = state.audio_capture.start_recording(meeting_id)
    return result


@app.post("/recording/stop")
async def stop_recording():
    """Stop audio recording"""
    result = state.audio_capture.stop_recording()
    return result


@app.get("/recording/status")
async def recording_status():
    """Get recording status"""
    return state.audio_capture.get_status()


@app.post("/transcribe")
async def transcribe_audio(request: TranscribeRequest, background_tasks: BackgroundTasks):
    """Transcribe an audio file"""
    audio_path = Path(request.audio_file)

    if not audio_path.exists():
        raise HTTPException(status_code=404, detail=f"Audio file not found: {request.audio_file}")

    # Start async transcription
    result = state.transcription_service.transcribe_async(
        str(audio_path),
        request.language
    )

    return {
        "success": True,
        "message": "Transcription started",
        "audio_file": request.audio_file
    }


@app.get("/transcribe/status")
async def transcription_status():
    """Get transcription job status"""
    return state.transcription_service.get_status()


@app.post("/transcribe/sync")
async def transcribe_sync(request: TranscribeRequest):
    """Transcribe audio file synchronously (blocking)"""
    audio_path = Path(request.audio_file)

    if not audio_path.exists():
        raise HTTPException(status_code=404, detail=f"Audio file not found: {request.audio_file}")

    transcriber = Transcriber(model_size="base")
    result = transcriber.transcribe(str(audio_path), request.language)

    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "Transcription failed"))

    return result


@app.get("/files/audio")
async def list_audio_files():
    """List recorded audio files"""
    data_dir = os.environ.get('DATA_DIR', '/data')
    audio_dir = Path(data_dir) / 'audio'
    files = []

    if audio_dir.exists():
        for f in audio_dir.glob("*.wav"):
            files.append({
                "name": f.name,
                "path": str(f),
                "size": f.stat().st_size,
                "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat()
            })

    return {"files": sorted(files, key=lambda x: x["modified"], reverse=True)}


@app.get("/files/transcripts")
async def list_transcripts():
    """List transcript files"""
    data_dir = os.environ.get('DATA_DIR', '/data')
    transcript_dir = Path(data_dir) / 'transcripts'
    files = []

    if transcript_dir.exists():
        for f in transcript_dir.glob("*.txt"):
            files.append({
                "name": f.name,
                "path": str(f),
                "size": f.stat().st_size,
                "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat()
            })

    return {"files": sorted(files, key=lambda x: x["modified"], reverse=True)}


@app.get("/files/transcript/{filename}")
async def get_transcript(filename: str):
    """Get transcript content"""
    data_dir = os.environ.get('DATA_DIR', '/data')
    transcript_path = Path(data_dir) / 'transcripts' / filename

    if not transcript_path.exists():
        raise HTTPException(status_code=404, detail="Transcript not found")

    with open(transcript_path, "r", encoding="utf-8") as f:
        content = f.read()

    return {"filename": filename, "content": content}


# Run server
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
