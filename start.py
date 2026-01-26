#!/usr/bin/env python3
"""
Notes Maker - Quick Start Script
Starts the UI server and opens the control panel in your browser
"""

import subprocess
import sys
import os
import webbrowser
import time
from pathlib import Path

PROJECT_DIR = Path(__file__).parent

def check_docker():
    """Check if Docker is running"""
    try:
        result = subprocess.run(['docker', 'info'], capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False

def check_containers():
    """Check if containers are running"""
    try:
        result = subprocess.run(
            ['docker', 'ps', '--format', '{{.Names}}'],
            capture_output=True, text=True
        )
        running = result.stdout.strip().split('\n')
        return 'orchestrator' in running and 'meeting-bot' in running
    except:
        return False

def start_containers():
    """Start the Docker containers"""
    print("Starting containers...")
    result = subprocess.run(
        ['docker-compose', 'up', '-d'],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        return False
    return True

def stop_containers():
    """Stop the Docker containers"""
    print("Stopping containers...")
    subprocess.run(['docker-compose', 'down'], cwd=PROJECT_DIR)

def serve_ui():
    """Serve the UI using Python's built-in server"""
    import http.server
    import socketserver

    PORT = 3000
    UI_DIR = PROJECT_DIR / 'ui'

    os.chdir(UI_DIR)

    Handler = http.server.SimpleHTTPRequestHandler

    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"\n{'='*50}")
        print(f"  Notes Maker Control Panel")
        print(f"  URL: http://localhost:{PORT}")
        print(f"{'='*50}")
        print(f"\nPress Ctrl+C to stop\n")

        # Open browser
        webbrowser.open(f'http://localhost:{PORT}')

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down UI server...")

def main():
    print("\n" + "="*50)
    print("  Notes Maker - Meeting Bot System")
    print("="*50 + "\n")

    # Check Docker
    if not check_docker():
        print("ERROR: Docker is not running!")
        print("Please start Docker Desktop and try again.")
        sys.exit(1)

    # Check if containers are running
    if not check_containers():
        print("Containers are not running.")
        start = input("Start containers? [Y/n]: ").strip().lower()
        if start != 'n':
            if not start_containers():
                print("Failed to start containers.")
                sys.exit(1)
            print("Waiting for containers to be ready...")
            time.sleep(5)
    else:
        print("Containers are already running.")

    # Serve UI
    print("\nStarting UI server...")
    serve_ui()

if __name__ == '__main__':
    main()
