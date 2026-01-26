#!/usr/bin/env python3
"""
Mock Transcription Module
Provides simulated transcription functionality without requiring Whisper
"""

import os
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional


class Transcriber:
    def __init__(self, model_size: str = "mock"):
        """
        Initialize Mock transcriber
        """
        self.model_size = model_size
        self.output_dir = Path("/data/transcripts")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def load_model(self):
        """Mock model loading"""
        print(f"[Mock Transcribe] Simulating model load: {self.model_size}")

    def transcribe(self, audio_path: str, language: str = "en") -> dict:
        """
        Mock transcription - returns sample data instead of actual transcription
        """
        audio_path = Path(audio_path)
        if not audio_path.exists():
            return {"success": False, "error": f"Audio file not found: {audio_path}"}

        print(f"[Mock Transcribe] Simulating processing: {audio_path}")

        # Generate mock transcript data
        mock_segments = [
            {"start": 0, "end": 5, "text": "Hello and welcome to the meeting."},
            {"start": 5, "end": 10, "text": "Today we'll discuss project updates."},
            {"start": 10, "end": 15, "text": "First, let's review the status."}
        ]
        
        mock_text = " ".join([seg["text"] for seg in mock_segments])

        # Generate output filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = audio_path.stem
        output_file = self.output_dir / f"{base_name}_transcript.txt"
        output_json = self.output_dir / f"{base_name}_transcript.json"

        # Save text transcript
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(self._format_transcript(mock_segments))

        # Save detailed JSON
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump({
                "audio_file": str(audio_path),
                "language": language,
                "duration": 15,  # Mock duration
                "text": mock_text,
                "segments": mock_segments
            }, f, indent=2, ensure_ascii=False)

        print(f"[Mock Transcribe] Saved mock transcript to: {output_file}")

        return {
            "success": True,
            "transcript_file": str(output_file),
            "json_file": str(output_json),
            "text": mock_text,
            "language": language,
            "duration": 15,  # Mock duration
            "segment_count": len(mock_segments)
        }

    def _format_transcript(self, segments: list) -> str:
        """Format segments into readable transcript with timestamps"""
        lines = []
        lines.append("=" * 60)
        lines.append("MEETING TRANSCRIPT")
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 60)
        lines.append("")

        for segment in segments:
            start_time = self._format_time(segment["start"])
            end_time = self._format_time(segment["end"])
            text = segment["text"].strip()

            lines.append(f"[{start_time} - {end_time}]")
            lines.append(f"{text}")
            lines.append("")

        lines.append("=" * 60)
        lines.append("END OF TRANSCRIPT")
        lines.append("=" * 60)

        return "\n".join(lines)

    def _format_time(self, seconds: float) -> str:
        """Convert seconds to HH:MM:SS format"""
        td = timedelta(seconds=seconds)
        hours, remainder = divmod(td.seconds, 3600)
        minutes, secs = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def get_available_models(self) -> list:
        """List available mock models"""
        return ["mock"]


class TranscriptionService:
    """Service wrapper for API integration"""

    def __init__(self, model_size: str = "mock"):
        self.transcriber = Transcriber(model_size)
        self.current_job = None

    def transcribe_async(self, audio_path: str, language: str = "en"):
        """Queue transcription job"""
        import threading

        self.current_job = {
            "status": "processing",
            "audio_path": audio_path,
            "started_at": datetime.now().isoformat()
        }

        def run():
            result = self.transcriber.transcribe(audio_path, language)
            self.current_job.update(result)
            self.current_job["status"] = "completed" if result.get("success") else "failed"
            self.current_job["completed_at"] = datetime.now().isoformat()

        thread = threading.Thread(target=run)
        thread.start()

        return {"status": "started", "audio_path": audio_path}

    def get_status(self) -> dict:
        """Get current transcription job status"""
        if self.current_job is None:
            return {"status": "idle"}
        return self.current_job