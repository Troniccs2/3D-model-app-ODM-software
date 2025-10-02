@echo off
REM run_odm.bat  --  Run OpenDroneMap in Docker for a given images folder
REM Usage: run_odm.bat "C:\path\to\datasets\SceneX\images"

set "IMAGES_DIR=%~1"
if "%IMAGES_DIR%"=="" (
    echo Usage: %~nx0 "C:\path\to\datasets\<scene>\images"
    exit /b 1
)

REM Resolve scene dir (= parent of images)
for %%I in ("%IMAGES_DIR%") do set "SCENE_DIR=%%~dpI.."
set "SCENE_DIR=%SCENE_DIR:\..=%"  REM normalize

echo.
echo [ODM] Images: %IMAGES_DIR%
echo [ODM] Scene : %SCENE_DIR%
echo.

REM Mount the whole scene folder so outputs land in odm_outputs
docker run --rm ^
    -v "%SCENE_DIR%":/datasets/scene ^
    opendronemap/odm ^
    --project-path /datasets ^
    scene ^
    --images /datasets/scene/images ^
    --orthophoto

if errorlevel 1 (
    echo [ODM] ERROR: Processing failed.
    exit /b %errorlevel%
    ) else (
    echo [ODM] Done.
    exit /b 0
)
