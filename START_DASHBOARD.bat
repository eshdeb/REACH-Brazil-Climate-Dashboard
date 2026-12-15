@echo off
cd /d "%~dp0"
set "PY=python"
if exist "%USERPROFILE%\reach-jupyter\Scripts\python.exe" set "PY=%USERPROFILE%\reach-jupyter\Scripts\python.exe"
"%PY%" restore_data.py
if errorlevel 1 goto end
"%PY%" app.py
:end
pause
