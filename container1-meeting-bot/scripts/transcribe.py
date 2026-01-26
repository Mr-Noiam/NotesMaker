#!/usr/bin/env python3
"""
Transcription Module using OpenAI Whisper
Converts meeting audio to timestamped text
"""

import whisper
import os
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional


class Transcriber:
    def __init__(self, model_size: str = "base"):
        """
        Initialize Whisper transcriber

        Model sizes:
        - tiny: Fastest, least accurate (~1GB VRAM)
        - base: Good balance (~1GB VRAM)
        - small: Better accuracy (~2GB VRAM)
        - medium: High accuracy (~5GB VRAM)
        - large: Best accuracy (~10GB VRAM)
        """
        self.model_size = model_size
        self.model = None
        self.output_dir = Path("/data/transcripts")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def load_model(self):
        """Load Whisper model (lazy loading)"""
        if self.model is None:
            print(f"[Transcribe] Loading Whisper model: {self.model_size}")
            self.model = whisper.load_model(self.model_size)
            print(f"[Transcribe] Model loaded successfully")

    def transcribe(self, audio_path: str, language: str = "en") -> dict:
        """
        Transcribe audio file to text

        Args:
            audio_path: Path to audio file (WAV, MP3, etc.)
            language: Language code (e.g., 'en', 'es', 'fr')

        Returns:
            Dictionary with transcription results
        """
        self.load_model()

        audio_path = Path(audio_path)
        if not audio_path.exists():
            return {"success": False, "error": f"Audio file not found: {audio_path}"}

        print(f"[Transcribe] Processing: {audio_path}")

        try:
            # Transcribe with Whisper
            result = self.model.transcribe(
                str(audio_path),
                language=language,
                task="transcribe",
                verbose=False,
                word_timestamps=True
            )

            # Process segments into formatted transcript
            transcript_text = self._format_transcript(result["segments"])

            # Generate output filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_name = audio_path.stem
            output_file = self.output_dir / f"{base_name}_transcript.txt"
            output_json = self.output_dir / f"{base_name}_transcript.json"

            # Save text transcript
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(transcript_text)

            # Save detailed JSON
            with open(output_json, "w", encoding="utf-8") as f:
                json.dump({
                    "audio_file": str(audio_path),
                    "language": result.get("language", language),
                    "duration": result["segments"][-1]["end"] if result["segments"] else 0,
                    "text": result["text"],
                    "segments": result["segments"]
                }, f, indent=2, ensure_ascii=False)

            print(f"[Transcribe] Saved transcript to: {output_file}")

            return {
                "success": True,
                "transcript_file": str(output_file),
                "json_file": str(output_json),
                "text": result["text"],
                "language": result.get("language", language),
                "duration": result["segments"][-1]["end"] if result["segments"] else 0,
                "segment_count": len(result["segments"])
            }

        except Exception as e:
            print(f"[Transcribe] Error: {e}")
            return {"success": False, "error": str(e)}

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
        """List available Whisper models"""
        return ["tiny", "base", "small", "medium", "large"]


class TranscriptionService:
    """Service wrapper for API integration"""

    def __init__(self, model_size: str = "base"):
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


# Standalone usage
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Whisper Transcription")
    parser.add_argument("audio_file", help="Path to audio file")
    parser.add_argument("--model", default="base", choices=["tiny", "base", "small", "medium", "large"])
    parser.add_argument("--language", default="en", help="Language code")
    args = parser.parse_args()

    transcriber = Transcriber(model_size=args.model)
    result = transcriber.transcribe(args.audio_file, args.language)

    print("\n" + "=" * 40)
    print("TRANSCRIPTION RESULT")
    print("=" * 40)

    if result["success"]:
        print(f"Transcript saved to: {result['transcript_file']}")
        print(f"Duration: {result['duration']:.1f} seconds")
        print(f"Segments: {result['segment_count']}")
        print(f"\nPreview:\n{result['text'][:500]}...")
    else:
        print(f"Error: {result['error']}")
