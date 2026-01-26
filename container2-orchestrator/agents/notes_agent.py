#!/usr/bin/env python3
"""
Notes Agent
Generates meeting notes from transcripts using Qwen CLI
"""

import subprocess
import asyncio
import os
import json
from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime
from .base_agent import BaseAgent, AgentStatus


class NotesAgent(BaseAgent):
    """
    Agent responsible for generating meeting notes using Qwen CLI

    Qwen CLI is similar to Claude Code / Gemini CLI - a terminal-based AI assistant.
    This agent interfaces with it to generate structured meeting notes from transcripts.
    """

    def __init__(self, orchestrator=None, notes_dir: str = None):
        super().__init__("NotesAgent", orchestrator)
        # Use environment variable or default
        data_dir = os.environ.get('DATA_DIR', '/data')
        self.notes_dir = Path(notes_dir) if notes_dir else Path(data_dir) / 'notes'
        self.notes_dir.mkdir(parents=True, exist_ok=True)
        self.qwen_session_dir = Path(os.environ.get('QWEN_SESSION_DIR', '/app/qwen-session'))

    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute notes generation tasks"""
        action = task.get("action")

        if action == "generate":
            return await self.generate_notes(
                task.get("transcript_file"),
                task.get("meeting_id"),
                task.get("template")
            )
        elif action == "check_qwen":
            return await self.check_qwen_status()
        else:
            return {"success": False, "error": f"Unknown action: {action}"}

    async def generate_notes(
        self,
        transcript_file: str,
        meeting_id: Optional[str] = None,
        template: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate meeting notes from transcript using Qwen CLI

        Args:
            transcript_file: Path to transcript file
            meeting_id: Optional meeting ID for naming
            template: Optional custom template
        """
        self.log(f"Generating notes from: {transcript_file}")
        self.status = AgentStatus.RUNNING

        transcript_path = Path(transcript_file)
        if not transcript_path.exists():
            return {"success": False, "error": f"Transcript not found: {transcript_file}"}

        # Read transcript
        with open(transcript_path, "r", encoding="utf-8") as f:
            transcript_content = f.read()

        # Generate meeting ID if not provided
        meeting_id = meeting_id or datetime.now().strftime("%Y%m%d_%H%M%S")

        # Build the prompt for Qwen CLI
        prompt = self._build_notes_prompt(transcript_content, template)

        try:
            # Execute Qwen CLI
            notes_content = await self._run_qwen_cli(prompt)

            if notes_content:
                # Save notes
                output_file = self.notes_dir / f"notes_{meeting_id}.md"
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(notes_content)

                self.log(f"Notes saved to: {output_file}")
                self.status = AgentStatus.SUCCESS

                return {
                    "success": True,
                    "notes_file": str(output_file),
                    "meeting_id": meeting_id,
                    "content_preview": notes_content[:500]
                }
            else:
                self.status = AgentStatus.FAILED
                return {"success": False, "error": "Qwen CLI returned empty response"}

        except Exception as e:
            self.log(f"Error generating notes: {e}", "error")
            self.status = AgentStatus.FAILED
            return {"success": False, "error": str(e)}

    def _build_notes_prompt(self, transcript: str, template: Optional[str] = None) -> str:
        """Build the prompt for Qwen CLI"""

        default_template = """
You are a professional meeting notes assistant. Generate comprehensive meeting notes from the following transcript.

## Output Format

Create notes in Markdown format with these sections:

# Meeting Notes - [Extract date from transcript if possible]

## Executive Summary
[2-3 sentence overview of the meeting]

## Key Discussion Points
- [Main topics discussed]
- [Important decisions made]
- [Problems identified]

## Action Items
- [ ] [Task description] - Assigned to: [Person if mentioned]
- [ ] [Task description]

## Decisions Made
1. [Decision 1]
2. [Decision 2]

## Important Quotes/Statements
> "[Any significant quotes]"

## Follow-up Required
- [Items needing follow-up]

## Next Steps
- [Planned next actions]

---

## TRANSCRIPT TO ANALYZE:

{transcript}

---

Please generate the meeting notes now. Be thorough but concise. Extract actionable insights.
"""

        if template:
            return template.format(transcript=transcript)
        else:
            return default_template.format(transcript=transcript)

    async def _run_qwen_cli(self, prompt: str) -> Optional[str]:
        """
        Run Qwen CLI with the given prompt

        Note: Qwen CLI needs to be logged in first (done manually during setup)
        """
        self.log("Invoking Qwen CLI...")

        # Create a temporary file with the prompt
        prompt_file = Path("/tmp/qwen_prompt.txt")
        with open(prompt_file, "w", encoding="utf-8") as f:
            f.write(prompt)

        try:
            # Method 1: Try using qwen CLI directly
            result = await self._try_qwen_direct(prompt)
            if result:
                return result

            # Method 2: Fallback to a simple Python-based generation
            # (In case Qwen CLI is not available)
            self.log("Qwen CLI not available, using fallback method")
            return await self._fallback_generation(prompt)

        except Exception as e:
            self.log(f"Qwen CLI error: {e}", "error")
            return await self._fallback_generation(prompt)

    async def _try_qwen_direct(self, prompt: str) -> Optional[str]:
        """Try to run Qwen CLI directly"""
        try:
            # Check if qwen command exists
            which_result = subprocess.run(
                ["which", "qwen"],
                capture_output=True,
                text=True
            )

            if which_result.returncode != 0:
                return None

            # Run qwen with the prompt
            # Note: The exact command depends on Qwen CLI's interface
            process = await asyncio.create_subprocess_exec(
                "qwen",
                "--prompt", prompt[:4000],  # Limit prompt size
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=120  # 2 minute timeout
            )

            if process.returncode == 0:
                return stdout.decode("utf-8")
            else:
                self.log(f"Qwen error: {stderr.decode('utf-8')}", "error")
                return None

        except asyncio.TimeoutError:
            self.log("Qwen CLI timed out", "error")
            return None
        except Exception as e:
            self.log(f"Qwen CLI exception: {e}", "error")
            return None

    async def _fallback_generation(self, prompt: str) -> str:
        """
        Fallback method when Qwen CLI is not available
        Generates basic structured notes from the transcript
        """
        self.log("Using fallback note generation")

        # Extract transcript from prompt
        transcript_start = prompt.find("## TRANSCRIPT TO ANALYZE:")
        if transcript_start > 0:
            transcript = prompt[transcript_start + len("## TRANSCRIPT TO ANALYZE:"):].strip()
            transcript = transcript.split("---")[0].strip()
        else:
            transcript = prompt

        # Basic parsing of transcript
        lines = transcript.split("\n")

        # Generate basic notes
        notes = f"""# Meeting Notes - {datetime.now().strftime("%Y-%m-%d %H:%M")}

## Executive Summary
This document contains notes from a meeting. The transcript has been processed for key information.

## Key Discussion Points
"""

        # Extract some key points (basic heuristic)
        key_points = []
        for line in lines[:50]:  # Look at first 50 lines
            line = line.strip()
            if len(line) > 30 and not line.startswith("["):
                key_points.append(f"- {line[:100]}...")
                if len(key_points) >= 5:
                    break

        if key_points:
            notes += "\n".join(key_points)
        else:
            notes += "- Review full transcript for details"

        notes += """

## Action Items
- [ ] Review meeting transcript for specific action items
- [ ] Follow up with participants

## Full Transcript
The complete transcript is available in the transcript file.

---
*Note: This is a basic summary. For AI-powered notes, ensure Qwen CLI is configured.*
"""

        return notes

    async def check_qwen_status(self) -> Dict[str, Any]:
        """Check if Qwen CLI is available and logged in"""
        try:
            # Check if qwen command exists
            result = subprocess.run(
                ["which", "qwen"],
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                # Try to get qwen status
                status_result = subprocess.run(
                    ["qwen", "--version"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                return {
                    "available": True,
                    "path": result.stdout.strip(),
                    "version": status_result.stdout.strip() if status_result.returncode == 0 else "unknown"
                }
            else:
                return {
                    "available": False,
                    "message": "Qwen CLI not found. Install and login required."
                }

        except Exception as e:
            return {
                "available": False,
                "error": str(e)
            }

    async def list_notes(self) -> Dict[str, Any]:
        """List generated notes files"""
        files = []

        for f in self.notes_dir.glob("*.md"):
            files.append({
                "name": f.name,
                "path": str(f),
                "size": f.stat().st_size,
                "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat()
            })

        return {"files": sorted(files, key=lambda x: x["modified"], reverse=True)}

    async def get_notes_content(self, filename: str) -> Dict[str, Any]:
        """Get notes file content"""
        notes_path = self.notes_dir / filename

        if not notes_path.exists():
            return {"success": False, "error": "Notes file not found"}

        with open(notes_path, "r", encoding="utf-8") as f:
            content = f.read()

        return {"success": True, "filename": filename, "content": content}
