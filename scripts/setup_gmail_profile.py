#!/usr/bin/env python3
"""
Gmail Profile Setup Script

This script helps you login to Gmail and save the Chrome profile.
The bot will use this saved profile to join meetings.

HOW IT WORKS:
1. Opens Chrome browser (visible, not headless)
2. You login to the bot's Gmail account manually
3. Chrome profile (cookies, session) is saved to ./data/chrome-profile/
4. When bot runs in headless mode, it uses this profile = stays logged in

YOU NEED:
- A Gmail account for the bot (create one if you don't have it)
- That's it! No credentials are stored in code.
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    print("=" * 60)
    print("GMAIL PROFILE SETUP")
    print("=" * 60)
    print()
    print("This will open a Chrome browser window.")
    print()
    print("You need to:")
    print("  1. Login to the bot's Gmail account")
    print("  2. (Optional) Go to meet.google.com and grant permissions")
    print("  3. Close the browser window when done")
    print()
    print("The profile will be saved automatically.")
    print()

    # Create profile directory
    profile_dir = Path("./data/chrome-profile")
    profile_dir.mkdir(parents=True, exist_ok=True)

    print(f"Profile will be saved to: {profile_dir.absolute()}")
    print()

    input("Press Enter to open Chrome...")

    # Check if running in Docker or local
    if os.path.exists("/.dockerenv"):
        print("Running in Docker - use docker-compose for this")
        return

    # Try to find Chrome/Chromium
    chrome_paths = [
        # Windows
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        # Linux
        "/usr/bin/chromium-browser",
        "/usr/bin/chromium",
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        # Mac
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]

    chrome_path = None
    for path in chrome_paths:
        if os.path.exists(path):
            chrome_path = path
            break

    if not chrome_path:
        print("ERROR: Chrome not found. Please install Chrome or set CHROME_PATH")
        print("Or run with: CHROME_PATH=/path/to/chrome python setup_gmail_profile.py")
        return

    print(f"Using Chrome at: {chrome_path}")
    print()
    print("Opening Chrome... Login to Gmail, then close the browser.")
    print()

    # Launch Chrome with profile
    cmd = [
        chrome_path,
        f"--user-data-dir={profile_dir.absolute()}",
        "--no-first-run",
        "--no-default-browser-check",
        "https://accounts.google.com"
    ]

    try:
        process = subprocess.run(cmd)
        print()
        print("=" * 60)
        print("Profile saved!")
        print("=" * 60)
        print()
        print("You can now run the bot. It will use the saved Gmail session.")
        print()

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
