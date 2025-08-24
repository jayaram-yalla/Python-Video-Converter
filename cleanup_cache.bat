@echo off
REM Python Video Converter - Cache Cleanup Script (Windows)
REM Created by Jayaram Yalla (https://www.linkedin.com/in/jayaramyalla/)
REM
REM This script removes Python cache files and directories from the project

echo 🧹 Cleaning up Python cache files...
echo.

REM Remove __pycache__ directories from source code
echo Removing __pycache__ directories from source code...
for /d /r "MacOS\src" %%i in (__pycache__) do (
    if exist "%%i" (
        rmdir /s /q "%%i" 2>nul
    )
)
for /d /r "WINDOWS\src" %%i in (__pycache__) do (
    if exist "%%i" (
        rmdir /s /q "%%i" 2>nul
    )
)

REM Remove .pyc files
echo Removing .pyc files...
del /s /q "MacOS\src\*.pyc" 2>nul
del /s /q "WINDOWS\src\*.pyc" 2>nul

REM Remove .pyo files
echo Removing .pyo files...
del /s /q "MacOS\src\*.pyo" 2>nul
del /s /q "WINDOWS\src\*.pyo" 2>nul

REM Remove .pyd files
echo Removing .pyd files...
del /s /q "MacOS\src\*.pyd" 2>nul
del /s /q "WINDOWS\src\*.pyd" 2>nul

REM Remove temporary files
echo Removing temporary video files...
del /q "*.tmp" 2>nul
del /q "*.converting" 2>nul
del /q "palette_*.png" 2>nul

echo.
echo ✅ Cache cleanup completed!
echo.
echo 📋 Summary:
echo    - Removed __pycache__ directories from source code
echo    - Removed .pyc, .pyo, .pyd files
echo    - Removed temporary conversion files
echo.
echo 💡 Note: Virtual environment cache files are preserved
pause
