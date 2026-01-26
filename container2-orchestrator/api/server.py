#!/usr/bin/env python3
"""
Orchestrator API Server
Main API for controlling the meeting notes system
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import asyncio
import os

import sys
sys.path.append('/app')
from agents import get_orchestrator, WorkflowState

app = FastAPI(
    title="Meeting Notes Orchestrator API",
    description="API to control the complete meeting notes workflow",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get orchestrator instance
BOT_URL = os.getenv("BOT_URL", "http://meeting-bot:8001")
orchestrator = get_orchestrator(bot_url=BOT_URL)


# Request/Response Models
class StartWorkflowRequest(BaseModel):
    meeting_url: str
    meeting_id: Optional[str] = None
    bot_name: Optional[str] = "Notes Bot"
    auto_leave: Optional[bool] = True

class ProcessTranscriptRequest(BaseModel):
    transcript_file: str
    meeting_id: Optional[str] = None

class GenerateNotesRequest(BaseModel):
    transcript_file: str
    meeting_id: Optional[str] = None
    template: Optional[str] = None


# API Endpoints

@app.get("/")
async def root():
    return {
        "service": "Meeting Notes Orchestrator",
        "status": "running",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "orchestrator": orchestrator.get_status(),
        "timestamp": datetime.now().isoformat()
    }


# ==================== Workflow Endpoints ====================

@app.post("/workflow/start")
async def start_workflow(request: StartWorkflowRequest):
    """
    Start the complete meeting notes workflow

    This will:
    1. Join the Google Meet
    2. Start recording
    3. Wait for meeting to end
    4. Transcribe the audio
    5. Generate notes using Qwen CLI
    """
    result = await orchestrator.start_workflow(
        meeting_url=request.meeting_url,
        meeting_id=request.meeting_id,
        bot_name=request.bot_name,
        auto_leave=request.auto_leave
    )

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))

    return result


@app.post("/workflow/stop")
async def stop_workflow(meeting_id: Optional[str] = None):
    """
    Stop the current workflow and process results

    Will leave the meeting, process the recording, and generate notes.
    """
    result = await orchestrator.stop_workflow(meeting_id)

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))

    return result


@app.get("/workflow/status")
async def workflow_status(meeting_id: Optional[str] = None):
    """Get workflow status"""
    return orchestrator.get_workflow_status(meeting_id)


@app.get("/workflow/all")
async def all_workflows():
    """Get all workflows"""
    return orchestrator.get_all_workflows()


# ==================== Meeting Endpoints ====================

@app.post("/meeting/join")
async def join_meeting(request: StartWorkflowRequest):
    """Join a meeting without starting the full workflow"""
    result = await orchestrator.meeting_agent.join_meeting(
        meeting_url=request.meeting_url,
        bot_name=request.bot_name,
        meeting_id=request.meeting_id
    )

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Failed to join"))

    return result


@app.post("/meeting/leave")
async def leave_meeting():
    """Leave the current meeting"""
    return await orchestrator.meeting_agent.leave_meeting()


@app.get("/meeting/status")
async def meeting_status():
    """Get current meeting status"""
    return await orchestrator.meeting_agent.get_meeting_status()


# ==================== Recording Endpoints ====================

@app.post("/recording/start")
async def start_recording(meeting_id: Optional[str] = None):
    """Start audio recording"""
    return await orchestrator.meeting_agent.start_recording(meeting_id)


@app.post("/recording/stop")
async def stop_recording():
    """Stop audio recording"""
    return await orchestrator.meeting_agent.stop_recording()


@app.get("/recording/files")
async def list_audio_files():
    """List recorded audio files"""
    return await orchestrator.meeting_agent.get_audio_files()


# ==================== Transcription Endpoints ====================

@app.post("/transcribe")
async def transcribe(request: ProcessTranscriptRequest):
    """Transcribe an audio file"""
    return await orchestrator.meeting_agent.transcribe(
        request.transcript_file,
        "en"
    )


@app.get("/transcripts")
async def list_transcripts():
    """List transcript files"""
    return await orchestrator.meeting_agent.get_transcripts()


@app.get("/transcript/{filename}")
async def get_transcript(filename: str):
    """Get transcript content"""
    return await orchestrator.meeting_agent.get_transcript_content(filename)


# ==================== Notes Endpoints ====================

@app.post("/notes/generate")
async def generate_notes(request: GenerateNotesRequest):
    """Generate notes from a transcript file"""
    result = await orchestrator.notes_agent.generate_notes(
        request.transcript_file,
        request.meeting_id,
        request.template
    )

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))

    return result


@app.get("/notes")
async def list_notes():
    """List generated notes files"""
    return await orchestrator.notes_agent.list_notes()


@app.get("/notes/{filename}")
async def get_notes(filename: str):
    """Get notes content"""
    return await orchestrator.notes_agent.get_notes_content(filename)


@app.get("/notes/qwen/status")
async def qwen_status():
    """Check Qwen CLI status"""
    return await orchestrator.notes_agent.check_qwen_status()


# ==================== Agent Status ====================

@app.get("/agents")
async def agent_status():
    """Get status of all agents"""
    return {
        "orchestrator": orchestrator.get_status(),
        "meeting_agent": orchestrator.meeting_agent.get_status(),
        "notes_agent": orchestrator.notes_agent.get_status()
    }


# Run server
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
