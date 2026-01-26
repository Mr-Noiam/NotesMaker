#!/usr/bin/env python3
"""
Transcription Module using whisper.cpp
Converts meeting audio to timestamped text
Uses whisper.cpp (C++ implementation) - much faster and smaller than Python whisper
"""

import subprocess
import os
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
import tempfile


class Transcriber:
    def __init__(self, model_size: str = "base.en"):
        """
        Initialize whisper.cpp transcriber

        Model sizes available:
        - tiny.en, tiny: Fastest, least accurate (~75MB)
        - base.en, base: Good balance (~150MB)  <- DEFAULT
        - small.en, small: Better accuracy (~500MB)
        - medium.en, medium: High accuracy (~1.5GB)
        - large: Best accuracy (~3GB)
        """
        self.model_size = model_size
        self.whisper_cpp_path = os.getenv("WHISPER_CPP_PATH", "/opt/whisper.cpp")
        self.model_path = f"{self.whisper_cpp_path}/models/ggml-{model_size}.bin"
        data_dir = os.environ.get('DATA_DIR', '/data')
        self.output_dir = Path(data_dir) / 'transcripts'
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def transcribe(self, audio_path: str, language: str = "en") -> dict:
        """
        Transcribe audio file to text using whisper.cpp

        Args:
            audio_path: Path to audio file (WAV recommended, 16kHz mono)
            language: Language code (e.g., 'en', 'es', 'fr')

        Returns:
            Dictionary with transcription results
        """
        audio_path = Path(audio_path)
        if not audio_path.exists():
            return {"success": False, "error": f"Audio file not found: {audio_path}"}

        print(f"[Transcribe] Processing: {audio_path}")

        # Check if model exists
        if not Path(self.model_path).exists():
            return {"success": False, "error": f"Model not found: {self.model_path}"}

        try:
            # Convert audio to 16kHz WAV if needed (whisper.cpp requirement)
            wav_file = self._prepare_audio(audio_path)

            # Generate output filename
            base_name = audio_path.stem
            output_txt = self.output_dir / f"{base_name}_transcript.txt"
            output_json = self.output_dir / f"{base_name}_transcript.json"

            # Run whisper.cpp (cmake build puts binaries in build/bin/)
            whisper_bin = f"{self.whisper_cpp_path}/build/bin/whisper-cli"
            # Fallback to old location if cmake build doesn't exist
            if not Path(whisper_bin).exists():
                whisper_bin = f"{self.whisper_cpp_path}/main"

            cmd = [
                whisper_bin,
                "-m", self.model_path,
                "-f", str(wav_file),
                "-l", language,
                "-otxt",  # Output as text
                "-of", str(self.output_dir / base_name),  # Output file prefix
                "--print-progress",
            ]

            print(f"[Transcribe] Running: {' '.join(cmd)}")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600  # 10 minute timeout
            )

            if result.returncode != 0:
                print(f"[Transcribe] Error: {result.stderr}")
                return {"success": False, "error": result.stderr}

            # Read the generated transcript
            # whisper.cpp outputs to {prefix}.txt
            whisper_output = self.output_dir / f"{base_name}.txt"

            if whisper_output.exists():
                with open(whisper_output, "r", encoding="utf-8") as f:
                    transcript_text = f.read()

                # Rename to our naming convention
                whisper_output.rename(output_txt)

                # Create formatted transcript
                formatted_transcript = self._format_transcript(transcript_text)
                with open(output_txt, "w", encoding="utf-8") as f:
                    f.write(formatted_transcript)

                # Save JSON metadata
                with open(output_json, "w", encoding="utf-8") as f:
                    json.dump({
                        "audio_file": str(audio_path),
                        "language": language,
                        "model": self.model_size,
                        "text": transcript_text,
                        "timestamp": datetime.now().isoformat()
                    }, f, indent=2, ensure_ascii=False)

                print(f"[Transcribe] Saved transcript to: {output_txt}")

                return {
                    "success": True,
                    "transcript_file": str(output_txt),
                    "json_file": str(output_json),
                    "text": transcript_text,
                    "language": language
                }
            else:
                return {"success": False, "error": "Whisper.cpp did not generate output file"}

        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Transcription timed out"}
        except Exception as e:
            print(f"[Transcribe] Error: {e}")
            return {"success": False, "error": str(e)}

    def _prepare_audio(self, audio_path: Path) -> Path:
        """Convert audio to 16kHz mono WAV (required by whisper.cpp)"""
        # If already a WAV, check if it needs conversion
        if audio_path.suffix.lower() == ".wav":
            # Use ffprobe to check format
            try:
                result = subprocess.run(
                    ["ffprobe", "-v", "error", "-show_entries",
                     "stream=sample_rate,channels", "-of", "json", str(audio_path)],
                    capture_output=True,
                    text=True
                )
                info = json.loads(result.stdout)
                streams = info.get("streams", [{}])
                if streams:
                    sample_rate = int(streams[0].get("sample_rate", 0))
                    channels = int(streams[0].get("channels", 0))
                    if sample_rate == 16000 and channels == 1:
                        return audio_path  # Already correct format
            except:
                pass

        # Convert using ffmpeg
        output_wav = audio_path.parent / f"{audio_path.stem}_16k.wav"
        cmd = [
            "ffmpeg", "-y",
            "-i", str(audio_path),
            "-ar", "16000",  # 16kHz sample rate
            "-ac", "1",      # Mono
            "-c:a", "pcm_s16le",  # 16-bit PCM
            str(output_wav)
        ]

        subprocess.run(cmd, capture_output=True, check=True)
        return output_wav

    def _format_transcript(self, text: str) -> str:
        """Format transcript with header"""
        lines = [
            "=" * 60,
            "MEETING TRANSCRIPT",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Model: whisper.cpp ({self.model_size})",
            "=" * 60,
            "",
            text,
            "",
            "=" * 60,
            "END OF TRANSCRIPT",
            "=" * 60
        ]
        return "\n".join(lines)


class TranscriptionService:
    """Service wrapper for API integration"""

    def __init__(self, model_size: str = "base.en"):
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

    parser = argparse.ArgumentParser(description="Whisper.cpp Transcription")
    parser.add_argument("audio_file", help="Path to audio file")
    parser.add_argument("--model", default="base.en", help="Model size")
    parser.add_argument("--language", default="en", help="Language code")
    args = parser.parse_args()

    transcriber = Transcriber(model_size=args.model)
    result = transcriber.transcribe(args.audio_file, args.language)

    print("\n" + "=" * 40)
    print("TRANSCRIPTION RESULT")
    print("=" * 40)

    if result["success"]:
        print(f"Transcript saved to: {result['transcript_file']}")
        print(f"\nPreview:\n{result['text'][:500]}...")
    else:
        print(f"Error: {result['error']}")
