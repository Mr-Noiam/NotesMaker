import subprocess
import threading
import sys
import os
import signal
import time
from pathlib import Path


def run_orchestrator():
    """Run the orchestrator service"""
    try:
        # Use absolute path for the orchestrator directory
        orchestrator_dir = os.path.join(os.path.dirname(__file__), "container2-orchestrator")
        print(f"Orchestrator: Directory: {orchestrator_dir}")

        # Determine the Python executable to use
        venv_python = os.path.join(os.path.dirname(__file__), ".venv", "bin", "python")
        if os.name == 'nt':  # Windows
            venv_python = os.path.join(os.path.dirname(__file__), ".venv", "Scripts", "python.exe")

        # Use the virtual environment Python if available, otherwise use system Python
        python_exec = venv_python if os.path.exists(venv_python) else sys.executable
        print(f"Orchestrator: Using Python executable: {python_exec}")

        # Set environment variables to use local data directories
        env = os.environ.copy()
        env['BOT_URL'] = "http://localhost:8001"  # Point to local meeting bot service
        print("Orchestrator: Starting server...")

        # Run the orchestrator service using the wrapper script with absolute path
        wrapper_script = os.path.join(orchestrator_dir, "run_orchestrator.py")
        print(f"Orchestrator: Running script: {wrapper_script}")

        process = subprocess.Popen([python_exec, wrapper_script], cwd=orchestrator_dir, env=env)

        # Keep the process running
        process.wait()
    except Exception as e:
        print(f"Error running orchestrator: {e}")
        import traceback
        traceback.print_exc()


def run_meeting_bot():
    """Run the meeting bot service"""
    try:
        # Use absolute path for the meeting bot directory
        meeting_bot_dir = os.path.join(os.path.dirname(__file__), "container1-meeting-bot")
        print(f"Meeting Bot: Directory: {meeting_bot_dir}")

        # Determine the Python executable to use
        venv_python = os.path.join(os.path.dirname(__file__), ".venv", "bin", "python")
        if os.name == 'nt':  # Windows
            venv_python = os.path.join(os.path.dirname(__file__), ".venv", "Scripts", "python.exe")

        # Use the virtual environment Python if available, otherwise use system Python
        python_exec = venv_python if os.path.exists(venv_python) else sys.executable
        print(f"Meeting Bot: Using Python executable: {python_exec}")

        # Set environment variables to use local data directories
        env = os.environ.copy()
        print("Meeting Bot: Starting server...")

        # Run the meeting bot service using the wrapper script with absolute path
        wrapper_script = os.path.join(meeting_bot_dir, "run_meeting_bot.py")
        print(f"Meeting Bot: Running script: {wrapper_script}")

        process = subprocess.Popen([python_exec, wrapper_script], cwd=meeting_bot_dir, env=env)

        # Keep the process running
        process.wait()
    except Exception as e:
        print(f"Error running meeting bot: {e}")
        import traceback
        traceback.print_exc()


def main():
    print("Starting Notes Maker System...")

    # Create data directories in the shared-data folder
    data_dirs = [
        os.path.join(os.path.dirname(__file__), "shared-data"),
        os.path.join(os.path.dirname(__file__), "shared-data", "notes"),
        os.path.join(os.path.dirname(__file__), "shared-data", "audio"),
        os.path.join(os.path.dirname(__file__), "shared-data", "transcripts")
    ]

    for dir_path in data_dirs:
        os.makedirs(dir_path, exist_ok=True)
        print(f"Ensured directory exists: {dir_path}")

    # Create threads for each service
    orchestrator_thread = threading.Thread(target=run_orchestrator, daemon=True)
    meeting_bot_thread = threading.Thread(target=run_meeting_bot, daemon=True)

    # Start both services
    print("Starting Orchestrator Service (Port 8000)...")
    orchestrator_thread.start()

    print("Starting Meeting Bot Service (Port 8001)...")
    meeting_bot_thread.start()

    print("Both services are running. Press Ctrl+C to stop.")

    try:
        # Keep the main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down services...")
        sys.exit(0)

if __name__ == "__main__":
    main()
