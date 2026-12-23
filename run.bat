@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (echo Run setup.bat first. & exit /b 1)
if not exist "build\cachelab.exe" call build.bat
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m streamlit run dashboard\app.py --server.address localhost %*
exit /b %errorlevel%
