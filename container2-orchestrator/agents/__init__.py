"""
Meeting Notes Orchestrator - Agent System

This package contains the multi-agent system for orchestrating
the meeting notes workflow:

- Orchestrator: Main controller
- MeetingAgent: Controls the meeting bot (Container 1)
- NotesAgent: Generates notes using Qwen CLI
"""

from .base_agent import BaseAgent, AgentStatus, AgentMessage
from .orchestrator import Orchestrator, get_orchestrator, WorkflowState
from .meeting_agent import MeetingAgent
from .notes_agent import NotesAgent

__all__ = [
    "BaseAgent",
    "AgentStatus",
    "AgentMessage",
    "Orchestrator",
    "get_orchestrator",
    "WorkflowState",
    "MeetingAgent",
    "NotesAgent"
]
