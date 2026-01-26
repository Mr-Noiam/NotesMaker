#!/usr/bin/env python3
"""
Meeting Agent
Controls the Meeting Bot in Container 1 via API calls
"""

import httpx
import asyncio
from typing import Dict, Any, Optional
from .base_agent import BaseAgent, AgentStatus


class MeetingAgent(BaseAgent):
    """
    Agent responsible for controlling the Meeting Bot (Container 1)

    Capabilities:
    - Join meetings
    - Leave meetings
    - Start/stop recording
    - Get meeting status
    - Trigger transcription
    """

    def __init__(self, orchestrator=None, bot_url: str = "http://meeting-bot:8001"):
        super().__init__("MeetingAgent", orchestrator)
        self.bot_url = bot_url
        self.current_meeting_id = None

    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute meeting-related tasks"""
        action = task.get("action")

        if action == "join":
            return await self.join_meeting(
                task.get("meeting_url"),
                task.get("bot_name", "Notes Bot"),
                task.get("meeting_id")
            )
        elif action == "leave":
            return await self.leave_meeting()
        elif action == "status":
            return await self.get_status()
        elif action == "start_recording":
            return await self.start_recording(task.get("meeting_id"))
        elif action == "stop_recording":
            return await self.stop_recording()
        elif action == "transcribe":
            return await self.transcribe(task.get("audio_file"), task.get("language", "en"))
        else:
            return {"success": False, "error": f"Unknown action: {action}"}

    async def join_meeting(
        self,
        meeting_url: str,
        bot_name: str = "Notes Bot",
        meeting_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Tell the bot to join a Google Meet meeting

        Args:
            meeting_url: Google Meet URL
            bot_name: Name to display in meeting
            meeting_id: Optional ID for this meeting session
        """
        self.log(f"Joining meeting: {meeting_url}")

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.bot_url}/join",
                    json={
                        "meeting_url": meeting_url,
                        "bot_name": bot_name,
                        "meeting_id": meeting_id
                    }
                )

                result = response.json()

                if result.get("success"):
                    self.current_meeting_id = result.get("meeting_id")
                    self.status = AgentStatus.RUNNING
                    self.log(f"Bot joining meeting. ID: {self.current_meeting_id}")
                else:
                    self.log(f"Failed to join: {result}", "error")

                return result

        except Exception as e:
            self.log(f"Error joining meeting: {e}", "error")
            return {"success": False, "error": str(e)}

    async def leave_meeting(self) -> Dict[str, Any]:
        """Tell the bot to leave the current meeting"""
        self.log("Leaving meeting...")

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(f"{self.bot_url}/leave")
                result = response.json()

                self.current_meeting_id = None
                self.status = AgentStatus.IDLE
                self.log("Left meeting")

                return result

        except Exception as e:
            self.log(f"Error leaving meeting: {e}", "error")
            return {"success": False, "error": str(e)}

    async def get_meeting_status(self) -> Dict[str, Any]:
        """Get current bot/meeting status"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.bot_url}/status")
                return response.json()

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def start_recording(self, meeting_id: Optional[str] = None) -> Dict[str, Any]:
        """Start audio recording"""
        self.log("Starting recording...")

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    f"{self.bot_url}/recording/start",
                    params={"meeting_id": meeting_id or self.current_meeting_id}
                )
                return response.json()

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def stop_recording(self) -> Dict[str, Any]:
        """Stop audio recording"""
        self.log("Stopping recording...")

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(f"{self.bot_url}/recording/stop")
                return response.json()

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def transcribe(self, audio_file: str, language: str = "en") -> Dict[str, Any]:
        """Request transcription of audio file"""
        self.log(f"Requesting transcription: {audio_file}")

        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(
                    f"{self.bot_url}/transcribe/sync",
                    json={"audio_file": audio_file, "language": language}
                )
                return response.json()

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_audio_files(self) -> Dict[str, Any]:
        """List available audio files"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.bot_url}/files/audio")
                return response.json()

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_transcripts(self) -> Dict[str, Any]:
        """List available transcripts"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.bot_url}/files/transcripts")
                return response.json()

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_transcript_content(self, filename: str) -> Dict[str, Any]:
        """Get transcript file content"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.bot_url}/files/transcript/{filename}")
                return response.json()

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def wait_for_meeting_end(self, check_interval: int = 30, max_duration: int = 7200):
        """
        Wait for meeting to end

        Args:
            check_interval: Seconds between status checks
            max_duration: Maximum wait time in seconds
        """
        self.log("Waiting for meeting to end...")
        elapsed = 0

        while elapsed < max_duration:
            status = await self.get_meeting_status()

            if not status.get("is_in_meeting"):
                self.log("Meeting has ended")
                return {"ended": True, "duration": elapsed}

            await asyncio.sleep(check_interval)
            elapsed += check_interval

        self.log("Max duration reached, leaving meeting")
        await self.leave_meeting()
        return {"ended": True, "duration": elapsed, "reason": "timeout"}
