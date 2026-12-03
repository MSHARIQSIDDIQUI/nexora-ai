@echo off
setlocal
cd /d "%~dp0"
echo Nexora setup installs open-source Python and Node dependencies from public registries.
echo Internet access and disk space are required. No AI provider is activated.
choice /M "Continue with dependency installation"
if errorlevel 2 exit /b 0
where python >nul 2>&1 || (echo Install Python 3.10 or later first. & pause & exit /b 1)
where npm >nul 2>&1 || (echo Install Node.js and npm first. & pause & exit /b 1)
python -m venv engine\.venv || goto failed
engine\.venv\Scripts\python.exe -m pip install -r engine\requirements.txt || goto failed
call npm install --no-audit --no-fund || goto failed
call npm run build || goto failed
echo Setup complete. Run start-windows.bat.
pause
exit /b 0
:failed
echo Setup failed. Review the error above. No automatic retry.
pause
exit /b 1
