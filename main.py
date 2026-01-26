import subprocess
import threading
import sys
import os
import signal
import time


def run_orchestrator():
    """Run the orchestrator service"""
    try:
        # Change to the orchestrator directory
        os.chdir(os.path.join(os.path.dirname(__file__), "container2-orchestrator"))

        # Determine the Python executable to use
        venv_python = os.path.join(os.path.dirname(__file__), ".venv", "bin", "python")
        if os.name == 'nt':  # Windows
            venv_python = os.path.join(os.path.dirname(__file__), ".venv", "Scripts", "python.exe")

        # Use the virtual environment Python if available, otherwise use system Python
        python_exec = venv_python if os.path.exists(venv_python) else sys.executable

        # Run the orchestrator service
        process = subprocess.Popen([python_exec, "-m", "api.server"])

        # Keep the process running
        process.wait()
    except Exception as e:
        print(f"Error running orchestrator: {e}")


def run_meeting_bot():
    """Run the meeting bot service"""
    try:
        # Change to the meeting bot directory
        os.chdir(os.path.join(os.path.dirname(__file__), "container1-meeting-bot"))

        # Run the meeting bot service using node
        process = subprocess.Popen(["node", "scripts/join_meeting.js"])

        # Keep the process running
        process.wait()
    except Exception as e:
        print(f"Error running meeting bot: {e}")


def main():
    print("Starting Notes Maker System...")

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
