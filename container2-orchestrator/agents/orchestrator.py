#!/usr/bin/env python3
"""
Orchestrator Agent
Main controller that coordinates all sub-agents for the meeting notes workflow
"""

import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum
from pathlib import Path

from .base_agent import BaseAgent, AgentStatus, AgentMessage
from .meeting_agent import MeetingAgent
from .notes_agent import NotesAgent


class WorkflowState(Enum):
    IDLE = "idle"
    JOINING_MEETING = "joining_meeting"
    IN_MEETING = "in_meeting"
    RECORDING = "recording"
    TRANSCRIBING = "transcribing"
    GENERATING_NOTES = "generating_notes"
    COMPLETED = "completed"
    FAILED = "failed"


class MeetingWorkflow:
    """Represents a complete meeting workflow"""

    def __init__(self, meeting_id: str, meeting_url: str):
        self.meeting_id = meeting_id
        self.meeting_url = meeting_url
        self.state = WorkflowState.IDLE
        self.started_at = datetime.now()
        self.completed_at = None
        self.audio_file = None
        self.transcript_file = None
        self.notes_file = None
        self.error = None
        self.logs: List[str] = []

    def log(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{timestamp}] {message}")

    def to_dict(self) -> Dict:
        return {
            "meeting_id": self.meeting_id,
            "meeting_url": self.meeting_url,
            "state": self.state.value,
            "started_at": self.started_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "audio_file": self.audio_file,
            "transcript_file": self.transcript_file,
            "notes_file": self.notes_file,
            "error": self.error,
            "logs": self.logs[-20:]  # Last 20 logs
        }


class Orchestrator(BaseAgent):
    """
    Main orchestrator that controls the entire meeting notes workflow

    Workflow:
    1. Receive meeting URL
    2. Tell MeetingAgent to join meeting
    3. Wait for meeting to end (or manual trigger)
    4. Get audio file from recording
    5. Request transcription
    6. Send transcript to NotesAgent
    7. NotesAgent generates notes using Qwen CLI
    8. Return final notes
    """

    def __init__(self, bot_url: str = "http://meeting-bot:8001"):
        super().__init__("Orchestrator", orchestrator=None)
        self.orchestrator = self  # Self-reference for sub-agents

        # Initialize sub-agents
        self.meeting_agent = MeetingAgent(orchestrator=self, bot_url=bot_url)
        self.notes_agent = NotesAgent(orchestrator=self)

        # Track workflows
        self.workflows: Dict[str, MeetingWorkflow] = {}
        self.current_workflow: Optional[MeetingWorkflow] = None

    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute orchestrator tasks"""
        action = task.get("action")

        if action == "start_workflow":
            return await self.start_workflow(
                task.get("meeting_url"),
                task.get("meeting_id"),
                task.get("bot_name", "Notes Bot"),
                task.get("auto_leave", True)
            )
        elif action == "stop_workflow":
            return await self.stop_workflow(task.get("meeting_id"))
        elif action == "get_status":
            return self.get_workflow_status(task.get("meeting_id"))
        elif action == "process_transcript":
            return await self.process_transcript_to_notes(
                task.get("transcript_file"),
                task.get("meeting_id")
            )
        else:
            return {"success": False, "error": f"Unknown action: {action}"}

    async def start_workflow(
        self,
        meeting_url: str,
        meeting_id: Optional[str] = None,
        bot_name: str = "Notes Bot",
        auto_leave: bool = True
    ) -> Dict[str, Any]:
        """
        Start the complete meeting notes workflow

        Args:
            meeting_url: Google Meet URL
            meeting_id: Optional meeting identifier
            bot_name: Name for the bot in the meeting
            auto_leave: Whether to automatically process when meeting ends
        """
        # Generate meeting ID
        meeting_id = meeting_id or datetime.now().strftime("%Y%m%d_%H%M%S")

        # Create workflow
        workflow = MeetingWorkflow(meeting_id, meeting_url)
        self.workflows[meeting_id] = workflow
        self.current_workflow = workflow

        self.log(f"Starting workflow for meeting: {meeting_id}")
        workflow.log(f"Workflow started for: {meeting_url}")

        try:
            # Step 1: Join meeting
            workflow.state = WorkflowState.JOINING_MEETING
            workflow.log("Joining meeting...")

            join_result = await self.meeting_agent.join_meeting(
                meeting_url,
                bot_name,
                meeting_id
            )

            if not join_result.get("success"):
                raise Exception(f"Failed to join meeting: {join_result.get('error', 'Unknown error')}")

            workflow.state = WorkflowState.IN_MEETING
            workflow.log("Successfully joined meeting")

            # Start background task for auto-processing
            if auto_leave:
                asyncio.create_task(self._workflow_background_task(meeting_id))

            return {
                "success": True,
                "meeting_id": meeting_id,
                "message": "Workflow started, bot is joining meeting",
                "workflow": workflow.to_dict()
            }

        except Exception as e:
            workflow.state = WorkflowState.FAILED
            workflow.error = str(e)
            workflow.log(f"Error: {e}")

            return {
                "success": False,
                "meeting_id": meeting_id,
                "error": str(e)
            }

    async def _workflow_background_task(self, meeting_id: str):
        """Background task to handle meeting end and processing"""
        workflow = self.workflows.get(meeting_id)
        if not workflow:
            return

        try:
            # Wait for meeting to end
            workflow.log("Monitoring meeting status...")
            end_result = await self.meeting_agent.wait_for_meeting_end(
                check_interval=30,
                max_duration=7200  # 2 hours max
            )

            workflow.log(f"Meeting ended: {end_result}")

            # Get the recording
            workflow.state = WorkflowState.TRANSCRIBING
            audio_files = await self.meeting_agent.get_audio_files()

            if audio_files.get("files"):
                # Get the most recent audio file
                latest_audio = audio_files["files"][0]
                workflow.audio_file = latest_audio["path"]
                workflow.log(f"Audio file: {workflow.audio_file}")

                # Transcribe
                workflow.log("Starting transcription...")
                transcript_result = await self.meeting_agent.transcribe(workflow.audio_file)

                if transcript_result.get("success"):
                    workflow.transcript_file = transcript_result.get("transcript_file")
                    workflow.log(f"Transcript: {workflow.transcript_file}")

                    # Generate notes
                    workflow.state = WorkflowState.GENERATING_NOTES
                    workflow.log("Generating meeting notes...")

                    notes_result = await self.notes_agent.generate_notes(
                        workflow.transcript_file,
                        meeting_id
                    )

                    if notes_result.get("success"):
                        workflow.notes_file = notes_result.get("notes_file")
                        workflow.state = WorkflowState.COMPLETED
                        workflow.completed_at = datetime.now()
                        workflow.log(f"Notes generated: {workflow.notes_file}")
                    else:
                        workflow.state = WorkflowState.FAILED
                        workflow.error = notes_result.get("error")
                        workflow.log(f"Notes generation failed: {workflow.error}")
                else:
                    workflow.state = WorkflowState.FAILED
                    workflow.error = transcript_result.get("error")
                    workflow.log(f"Transcription failed: {workflow.error}")
            else:
                workflow.state = WorkflowState.FAILED
                workflow.error = "No audio file found"
                workflow.log("Error: No audio file recorded")

        except Exception as e:
            workflow.state = WorkflowState.FAILED
            workflow.error = str(e)
            workflow.log(f"Workflow error: {e}")

    async def stop_workflow(self, meeting_id: Optional[str] = None) -> Dict[str, Any]:
        """Stop the current workflow and process results"""
        meeting_id = meeting_id or (self.current_workflow.meeting_id if self.current_workflow else None)

        if not meeting_id or meeting_id not in self.workflows:
            return {"success": False, "error": "No active workflow found"}

        workflow = self.workflows[meeting_id]
        workflow.log("Manual stop requested")

        # Leave meeting and stop recording
        leave_result = await self.meeting_agent.leave_meeting()
        workflow.log(f"Left meeting: {leave_result}")

        # Get audio file
        audio_files = await self.meeting_agent.get_audio_files()

        if audio_files.get("files"):
            workflow.audio_file = audio_files["files"][0]["path"]

            # Process transcript and notes
            await self._process_recording(workflow)

        return {
            "success": True,
            "workflow": workflow.to_dict()
        }

    async def _process_recording(self, workflow: MeetingWorkflow):
        """Process recording to transcript and notes"""
        if not workflow.audio_file:
            workflow.log("No audio file to process")
            return

        # Transcribe
        workflow.state = WorkflowState.TRANSCRIBING
        workflow.log("Transcribing audio...")

        transcript_result = await self.meeting_agent.transcribe(workflow.audio_file)

        if transcript_result.get("success"):
            workflow.transcript_file = transcript_result.get("transcript_file")
            workflow.log(f"Transcription complete: {workflow.transcript_file}")

            # Generate notes
            workflow.state = WorkflowState.GENERATING_NOTES
            workflow.log("Generating notes...")

            notes_result = await self.notes_agent.generate_notes(
                workflow.transcript_file,
                workflow.meeting_id
            )

            if notes_result.get("success"):
                workflow.notes_file = notes_result.get("notes_file")
                workflow.state = WorkflowState.COMPLETED
                workflow.completed_at = datetime.now()
                workflow.log("Workflow completed successfully!")
            else:
                workflow.error = notes_result.get("error")
                workflow.log(f"Notes generation failed: {workflow.error}")
        else:
            workflow.error = transcript_result.get("error")
            workflow.log(f"Transcription failed: {workflow.error}")

    async def process_transcript_to_notes(
        self,
        transcript_file: str,
        meeting_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Directly process a transcript file to notes"""
        meeting_id = meeting_id or datetime.now().strftime("%Y%m%d_%H%M%S")

        self.log(f"Processing transcript to notes: {transcript_file}")

        result = await self.notes_agent.generate_notes(transcript_file, meeting_id)

        return result

    def get_workflow_status(self, meeting_id: Optional[str] = None) -> Dict[str, Any]:
        """Get status of a workflow"""
        if meeting_id:
            workflow = self.workflows.get(meeting_id)
            if workflow:
                return {"success": True, "workflow": workflow.to_dict()}
            else:
                return {"success": False, "error": "Workflow not found"}

        # Return current workflow status
        if self.current_workflow:
            return {"success": True, "workflow": self.current_workflow.to_dict()}

        return {"success": True, "workflows": {k: v.to_dict() for k, v in self.workflows.items()}}

    def get_all_workflows(self) -> Dict[str, Any]:
        """Get all workflows"""
        return {
            "current": self.current_workflow.to_dict() if self.current_workflow else None,
            "all": {k: v.to_dict() for k, v in self.workflows.items()}
        }

    async def receive_message(self, message: AgentMessage):
        """Receive messages from sub-agents"""
        self.log(f"Received message from {message.sender}: {message.action}")

        # Handle different message types
        if message.action.endswith("_response"):
            self.log(f"Task completed by {message.sender}")
        elif message.action.endswith("_error"):
            self.log(f"Error from {message.sender}: {message.payload}")


# Singleton instance
_orchestrator_instance: Optional[Orchestrator] = None


def get_orchestrator(bot_url: str = "http://meeting-bot:8001") -> Orchestrator:
    """Get or create the orchestrator instance"""
    global _orchestrator_instance
    if _orchestrator_instance is None:
        _orchestrator_instance = Orchestrator(bot_url=bot_url)
    return _orchestrator_instance
