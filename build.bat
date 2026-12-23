@echo off
setlocal
cd /d "%~dp0"
if exist "C:\msys64\ucrt64\bin\g++.exe" set "PATH=C:\msys64\ucrt64\bin;%PATH%"
where g++ >nul 2>&1 || (echo Install MSYS2 UCRT64 G++ as described in README.md & exit /b 1)
if not exist build mkdir build
g++ -std=c++17 -Wall -Wextra -O2 -static src\main.cpp src\cache.cpp -o build\cachelab.exe
if errorlevel 1 (echo Build failed. Check the C++17 compiler. & exit /b 1)
echo CacheLab built successfully.
