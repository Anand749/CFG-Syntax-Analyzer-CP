@echo off
echo Starting CFG Parser Backend Server...
echo.

cd /d "%~dp0backend"

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.7+ and try again
    pause
    exit /b 1
)

REM Check if requirements are installed
echo Checking dependencies...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo Installing required dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo Error: Failed to install dependencies
        pause
        exit /b 1
    )
)

echo.
echo Starting Flask API server...
echo Backend will be available at: http://localhost:5000
echo.
echo To use the web interface:
echo 1. Keep this window open
echo 2. Open frontend/index.html in your web browser
echo    OR
echo 3. Serve frontend with: python -m http.server 8080 (from frontend directory)
echo    Then visit: http://localhost:8080
echo.
echo Press Ctrl+C to stop the server
echo.

python api_server.py

pause