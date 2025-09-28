@echo off
REM --- run_odm.bat ---
REM This script executes the OpenDroneMap Docker command.

set "INPUT_FOLDER_PATH=%~1"

if "%INPUT_FOLDER_PATH%"=="" (
    echo ERROR: No folder path was provided.
    exit /b 1
)

echo Starting ODM for folder: %INPUT_FOLDER_PATH%
echo.

docker run --rm -v "%INPUT_FOLDER_PATH%":/data opendronemap/odm /data

if %errorlevel% neq 0 (
    echo.
    echo ERROR: OpenDroneMap processing failed!
    exit /b %errorlevel%
) else (
    echo.
    echo OpenDroneMap processing finished successfully.
    exit /b 0
)