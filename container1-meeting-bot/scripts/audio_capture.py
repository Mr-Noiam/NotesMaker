#!/usr/bin/env python3
"""
Audio Capture Module
Captures audio from PulseAudio virtual sink during Google Meet sessions
"""

import subprocess
import os
import signal
import time
import threading
from datetime import datetime
from pathlib import Path


class AudioCapture:
    def __init__(self, output_dir: str = "/data/audio"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.process = None
        self.is_recording = False
        self.current_file = None
        self.start_time = None

    def start_recording(self, meeting_id: str = None) -> dict:
        """Start recording audio from PulseAudio"""
        if self.is_recording:
            return {"success": False, "message": "Already recording"}

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        meeting_id = meeting_id or timestamp
        self.current_file = self.output_dir / f"meeting_{meeting_id}.wav"

        print(f"[Audio] Starting recording to: {self.current_file}")

        try:
            # FFmpeg command to capture from PulseAudio
            cmd = [
                "ffmpeg",
                "-y",  # Overwrite output file
                "-f", "pulse",  # PulseAudio input
                "-i", "default",  # Default audio source
                "-ac", "1",  # Mono audio
                "-ar", "16000",  # 16kHz sample rate (optimal for Whisper)
                "-acodec", "pcm_s16le",  # WAV format
                str(self.current_file)
            ]

            # Alternative command for ALSA if PulseAudio not available
            cmd_alsa = [
                "ffmpeg",
                "-y",
                "-f", "alsa",
                "-i", "default",
                "-ac", "1",
                "-ar", "16000",
                "-acodec", "pcm_s16le",
                str(self.current_file)
            ]

            # Try PulseAudio first, then ALSA
            try:
                self.process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    preexec_fn=os.setsid
                )
            except Exception:
                print("[Audio] PulseAudio failed, trying ALSA...")
                self.process = subprocess.Popen(
                    cmd_alsa,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    preexec_fn=os.setsid
                )

            self.is_recording = True
            self.start_time = time.time()

            print(f"[Audio] Recording started (PID: {self.process.pid})")

            return {
                "success": True,
                "message": "Recording started",
                "file": str(self.current_file),
                "pid": self.process.pid
            }

        except Exception as e:
            print(f"[Audio] Error starting recording: {e}")
            return {"success": False, "message": str(e)}

    def stop_recording(self) -> dict:
        """Stop recording and return the audio file path"""
        if not self.is_recording or not self.process:
            return {"success": False, "message": "Not recording"}

        print("[Audio] Stopping recording...")

        try:
            # Send SIGINT to stop FFmpeg gracefully
            os.killpg(os.getpgid(self.process.pid), signal.SIGINT)

            # Wait for process to finish
            self.process.wait(timeout=10)

            duration = time.time() - self.start_time

            self.is_recording = False
            file_path = str(self.current_file)

            # Check if file was created
            if self.current_file.exists():
                file_size = self.current_file.stat().st_size
                print(f"[Audio] Recording saved: {file_path} ({file_size} bytes, {duration:.1f}s)")

                return {
                    "success": True,
                    "message": "Recording stopped",
                    "file": file_path,
                    "duration": duration,
                    "size": file_size
                }
            else:
                return {
                    "success": False,
                    "message": "Recording file not created",
                    "file": file_path
                }

        except subprocess.TimeoutExpired:
            # Force kill if it doesn't stop
            os.killpg(os.getpgid(self.process.pid), signal.SIGKILL)
            return {"success": False, "message": "Had to force kill recording"}
        except Exception as e:
            print(f"[Audio] Error stopping recording: {e}")
            return {"success": False, "message": str(e)}
        finally:
            self.process = None
            self.current_file = None
            self.start_time = None

    def get_status(self) -> dict:
        """Get current recording status"""
        status = {
            "is_recording": self.is_recording,
            "current_file": str(self.current_file) if self.current_file else None,
        }

        if self.is_recording and self.start_time:
            status["duration"] = time.time() - self.start_time
            status["pid"] = self.process.pid if self.process else None

        return status


class AudioCaptureXvfb(AudioCapture):
    """Audio capture for headless environment using Xvfb + PulseAudio"""

    def __init__(self, output_dir: str = "/data/audio"):
        super().__init__(output_dir)
        self.xvfb_process = None
        self.pulse_process = None

    def setup_virtual_display(self):
        """Set up Xvfb virtual display"""
        print("[Audio] Setting up virtual display...")

        try:
            # Start Xvfb
            self.xvfb_process = subprocess.Popen(
                ["Xvfb", ":99", "-screen", "0", "1920x1080x24"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            os.environ["DISPLAY"] = ":99"
            print("[Audio] Xvfb started on :99")

        except Exception as e:
            print(f"[Audio] Error setting up Xvfb: {e}")

    def setup_pulseaudio(self):
        """Set up PulseAudio with virtual sink"""
        print("[Audio] Setting up PulseAudio...")

        try:
            # Start PulseAudio daemon
            subprocess.run(
                ["pulseaudio", "--start", "--exit-idle-time=-1"],
                check=True
            )

            # Create a virtual sink for capturing
            subprocess.run([
                "pactl", "load-module", "module-null-sink",
                "sink_name=virtual_speaker",
                "sink_properties=device.description=VirtualSpeaker"
            ], check=True)

            # Set as default
            subprocess.run([
                "pactl", "set-default-sink", "virtual_speaker"
            ], check=True)

            print("[Audio] PulseAudio configured with virtual sink")

        except Exception as e:
            print(f"[Audio] Error setting up PulseAudio: {e}")

    def cleanup(self):
        """Clean up virtual display and audio"""
        if self.xvfb_process:
            self.xvfb_process.terminate()

        subprocess.run(["pulseaudio", "--kill"], capture_output=True)


# Standalone usage
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Audio Capture for Meeting Bot")
    parser.add_argument("action", choices=["start", "stop", "status"])
    parser.add_argument("--meeting-id", help="Meeting ID for filename")
    parser.add_argument("--output-dir", default="/data/audio", help="Output directory")
    args = parser.parse_args()

    capture = AudioCapture(output_dir=args.output_dir)

    if args.action == "start":
        result = capture.start_recording(args.meeting_id)
        print(result)

        # Keep running until interrupted
        try:
            while capture.is_recording:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nInterrupted, stopping...")
            result = capture.stop_recording()
            print(result)

    elif args.action == "stop":
        result = capture.stop_recording()
        print(result)

    elif args.action == "status":
        print(capture.get_status())
