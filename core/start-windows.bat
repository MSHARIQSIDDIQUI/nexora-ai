@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1 || (echo Python 3.10 or later is required. & pause & exit /b 1)
where npm >nul 2>&1 || (echo Node.js and npm are required. & pause & exit /b 1)
if not exist "engine\.venv\Scripts\python.exe" (
 echo Run setup-windows.bat first.
 pause
 exit /b 1
)
if not exist "node_modules" (
 echo Run setup-windows.bat first.
 pause
 exit /b 1
)
start "Nexora local engine" /D "%~dp0engine" "%~dp0engine\.venv\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8765
start "Nexora interface" /D "%~dp0" cmd /k npm run dev -- --host 127.0.0.1 --port 4173 --strictPort
echo Wait for both windows to report ready, then open http://127.0.0.1:4173
echo Close both server windows to stop Nexora.
pause
