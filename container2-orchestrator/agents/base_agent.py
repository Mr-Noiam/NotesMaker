#!/usr/bin/env python3
"""
Base Agent Class
Foundation for all sub-agents in the orchestration system
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from datetime import datetime
from enum import Enum
import asyncio
import logging

logging.basicConfig(level=logging.INFO)


class AgentStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    WAITING = "waiting"


class AgentMessage:
    """Message passed between agents"""

    def __init__(
        self,
        sender: str,
        receiver: str,
        action: str,
        payload: Dict[str, Any],
        correlation_id: Optional[str] = None
    ):
        self.sender = sender
        self.receiver = receiver
        self.action = action
        self.payload = payload
        self.correlation_id = correlation_id or datetime.now().strftime("%Y%m%d%H%M%S%f")
        self.timestamp = datetime.now()

    def to_dict(self) -> Dict:
        return {
            "sender": self.sender,
            "receiver": self.receiver,
            "action": self.action,
            "payload": self.payload,
            "correlation_id": self.correlation_id,
            "timestamp": self.timestamp.isoformat()
        }


class BaseAgent(ABC):
    """
    Base class for all agents in the system

    Agents are responsible for specific tasks:
    - MeetingAgent: Controls the meeting bot (Container 1)
    - TranscriptAgent: Processes transcripts
    - NotesAgent: Generates notes using Qwen CLI
    """

    def __init__(self, name: str, orchestrator=None):
        self.name = name
        self.status = AgentStatus.IDLE
        self.orchestrator = orchestrator
        self.logger = logging.getLogger(f"Agent.{name}")
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.results: Dict[str, Any] = {}

    @abstractmethod
    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's main task

        Args:
            task: Task parameters

        Returns:
            Result dictionary
        """
        pass

    async def handle_message(self, message: AgentMessage) -> Optional[AgentMessage]:
        """Handle incoming message from orchestrator or other agents"""
        self.logger.info(f"Received message: {message.action} from {message.sender}")

        try:
            self.status = AgentStatus.RUNNING

            # Execute the action
            result = await self.execute(message.payload)

            self.status = AgentStatus.SUCCESS
            self.results[message.correlation_id] = result

            # Send response back
            return AgentMessage(
                sender=self.name,
                receiver=message.sender,
                action=f"{message.action}_response",
                payload=result,
                correlation_id=message.correlation_id
            )

        except Exception as e:
            self.status = AgentStatus.FAILED
            self.logger.error(f"Error handling message: {e}")

            return AgentMessage(
                sender=self.name,
                receiver=message.sender,
                action=f"{message.action}_error",
                payload={"error": str(e)},
                correlation_id=message.correlation_id
            )

    def get_status(self) -> Dict[str, Any]:
        """Get agent status"""
        return {
            "name": self.name,
            "status": self.status.value,
            "results_count": len(self.results)
        }

    async def send_to_orchestrator(self, action: str, payload: Dict[str, Any]):
        """Send message to orchestrator"""
        if self.orchestrator:
            message = AgentMessage(
                sender=self.name,
                receiver="orchestrator",
                action=action,
                payload=payload
            )
            await self.orchestrator.receive_message(message)

    def log(self, message: str, level: str = "info"):
        """Log a message"""
        getattr(self.logger, level)(f"[{self.name}] {message}")
