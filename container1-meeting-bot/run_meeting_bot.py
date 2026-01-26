#!/usr/bin/env python3
"""
Wrapper script to run the meeting bot service with proper path configuration
"""

import os
import sys
from pathlib import Path

# Add the parent directory and scripts directory to the Python path
current_dir = Path(__file__).parent
parent_dir = current_dir.parent.resolve()
scripts_dir = current_dir / "scripts"

sys.path.insert(0, str(scripts_dir))
sys.path.insert(0, str(parent_dir))

# Set environment to use local shared-data directory
shared_data_dir = str(parent_dir / 'shared-data')
os.environ['DATA_DIR'] = shared_data_dir

# Ensure Node.js is available in PATH
node_path = '/usr/bin/node'
if os.path.exists(node_path):
    os.environ['PATH'] = f"{os.path.dirname(node_path)}:{os.environ.get('PATH', '')}"

# Patch the hardcoded paths before importing
original_path_exists = os.path.exists
def patched_path_exists(path):
    if isinstance(path, str) and path.startswith("/data/"):
        # Redirect /data/... to ../shared-data/...
        redirected_path = path.replace("/data/", f"{shared_data_dir}/")
        return original_path_exists(redirected_path)
    return original_path_exists(path)

os.path.exists = patched_path_exists

# Also patch os.mkdir
original_mkdir = os.mkdir
def patched_mkdir(path, *args, **kwargs):
    if isinstance(path, str) and path.startswith("/data/"):
        # Redirect /data/... to ../shared-data/...
        redirected_path = path.replace("/data/", f"{shared_data_dir}/")
        return original_mkdir(redirected_path, *args, **kwargs)
    return original_mkdir(path, *args, **kwargs)

os.mkdir = patched_mkdir

# Also patch Path.mkdir
original_path_mkdir = Path.mkdir
def patched_path_mkdir(self, *args, **kwargs):
    path_str = str(self)
    if path_str.startswith("/data/"):
        # Redirect /data/... to ../shared-data/...
        redirected_path = Path(str(self).replace("/data/", f"{shared_data_dir}/"))
        return original_path_mkdir(redirected_path, *args, **kwargs)
    return original_path_mkdir(self, *args, **kwargs)

Path.mkdir = patched_path_mkdir

# Now import and run the server
from api.server import app
import uvicorn

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001, reload=False)