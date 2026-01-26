#!/usr/bin/env python3
"""
Wrapper script to run the orchestrator service with proper path configuration
Works on both Windows and Linux
"""

import os
import sys
from pathlib import Path
import builtins

# Add the current directory and parent to Python path
current_dir = Path(__file__).parent.resolve()
parent_dir = current_dir.parent.resolve()
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(parent_dir))

# Determine shared-data directory
shared_data_dir = parent_dir / 'shared-data'
shared_data_dir.mkdir(parents=True, exist_ok=True)
(shared_data_dir / 'audio').mkdir(exist_ok=True)
(shared_data_dir / 'transcripts').mkdir(exist_ok=True)
(shared_data_dir / 'notes').mkdir(exist_ok=True)

os.environ['DATA_DIR'] = str(shared_data_dir)

def redirect_path(path_str):
    """Redirect /data/ paths to local shared-data directory"""
    if isinstance(path_str, str) and path_str.startswith("/data/"):
        return str(shared_data_dir / path_str[6:])  # Remove "/data/" prefix
    return path_str

# Patch os.path.exists
_original_exists = os.path.exists
def patched_exists(path):
    return _original_exists(redirect_path(path))
os.path.exists = patched_exists

# Patch os.makedirs
_original_makedirs = os.makedirs
def patched_makedirs(path, *args, **kwargs):
    return _original_makedirs(redirect_path(path), *args, **kwargs)
os.makedirs = patched_makedirs

# Patch builtins.open to redirect /data/ paths
_original_open = builtins.open
def patched_open(file, *args, **kwargs):
    return _original_open(redirect_path(str(file)), *args, **kwargs)
builtins.open = patched_open

# Patch Path class
_original_path_init = Path.__new__
class PatchedPath(type(Path())):
    def __new__(cls, *args, **kwargs):
        if args and isinstance(args[0], str) and args[0].startswith("/data/"):
            args = (redirect_path(args[0]),) + args[1:]
        return super().__new__(cls, *args, **kwargs)

# Now import and run the server
from api.server import app
import uvicorn

if __name__ == "__main__":
    # Set the bot URL to point to the local meeting bot
    os.environ['BOT_URL'] = os.environ.get('BOT_URL', 'http://localhost:8001')
    print(f"Starting Orchestrator API server...")
    print(f"Data directory: {shared_data_dir}")
    print(f"Bot URL: {os.environ['BOT_URL']}")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)