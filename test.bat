@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (echo Run setup.bat first. & exit /b 1)
call build.bat
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m pytest -q tests
exit /b %errorlevel%
