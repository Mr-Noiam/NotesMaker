@echo off
echo ============================================
echo   Chrome Login Setup for Notes Maker
echo ============================================
echo.
echo This will open Chrome inside Docker with a visible window.
echo You need to:
echo   1. Login to your Google account
echo   2. Go to meet.google.com and accept permissions
echo   3. Close the browser when done
echo.
echo Press any key to start...
pause > nul

echo.
echo Starting Chrome in Docker (this may take a moment)...
echo.

REM Run Chrome with VNC for visible window
docker run -it --rm ^
    -v "%cd%\data\chrome-profile:/app/profile" ^
    -p 5900:5900 ^
    -e DISPLAY=:99 ^
    --privileged ^
    --shm-size=2gb ^
    notesmaker-meetingbot:latest ^
    bash -c "Xvfb :99 -screen 0 1920x1080x24 & sleep 2 && /opt/chromium/chrome-linux/chrome --no-sandbox --user-data-dir=/app/profile --disable-gpu https://accounts.google.com"

echo.
echo ============================================
echo   Setup Complete!
echo ============================================
echo.
echo Your Chrome profile is saved. Now run:
echo   docker-compose up -d
echo.
pause
