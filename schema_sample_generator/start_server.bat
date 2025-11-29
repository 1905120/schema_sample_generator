@echo off
echo Starting File Viewer Server...
echo.

REM Start the Python server in the background
start "File Viewer Server" python simple_server.py

REM Wait a moment for the server to start
timeout /t 3 /nobreak >nul

REM Open the default browser to the server URL
start http://localhost:8080

echo.
echo Server started at http://localhost:8080
echo Browser should open automatically
echo.
echo Press any key to stop the server...
pause >nul

REM Kill the server process when user presses a key
taskkill /f /fi "WindowTitle eq File Viewer Server*" >nul 2>&1
echo Server stopped.