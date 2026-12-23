@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 python -m venv .venv
 if errorlevel 1 (echo Install Python 3.13 with pip and PATH enabled. & exit /b 1)
)
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 (echo Check network access and Python version. & exit /b 1)
call build.bat
exit /b %errorlevel%
