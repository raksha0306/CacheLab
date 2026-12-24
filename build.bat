@echo off
setlocal
cd /d "%~dp0"
if exist "C:\msys64\ucrt64\bin\gcc.exe" set "PATH=C:\msys64\ucrt64\bin;%PATH%"
where gcc >nul 2>&1 || (echo Install MSYS2 UCRT64 GCC as described in README.md & exit /b 1)
if not exist build mkdir build
gcc -std=c17 -Wall -Wextra -Wpedantic -O2 -static src\main.c src\cache.c -o build\cachelab.exe
if errorlevel 1 (echo Build failed. Check the C17 compiler. & exit /b 1)
echo CacheLab C17 engine built successfully.
