@echo off
setlocal EnableDelayedExpansion

REM ===== locate python =====
for /f "delims=" %%i in ('where python 2^>nul') do ( set "PYTHON=%%i" & goto :py_found )
for /f "delims=" %%i in ('where py 2^>nul')     do ( set "PYTHON=%%i" & goto :py_found )

echo [ERR] Python not found on PATH.
echo       Install Python and try again.
pause
exit /b 1

:py_found
echo [OK ] Using Python: %PYTHON%

REM ===== create venv if needed =====
if not exist "venv\Scripts\python.exe" (
    echo [SET] Creating virtual environment...
    "%PYTHON%" -m venv venv
    if errorlevel 1 (
        echo [ERR] Failed to create venv.
        pause
        exit /b 1
    )
)

REM ===== activate venv =====
call "venv\Scripts\activate.bat"
if errorlevel 1 (
    echo [ERR] Failed to activate venv.
    pause
    exit /b 1
)

REM ===== upgrade pip (first time only marker) =====
if not exist ".venv_bootstrapped" (
    echo [SET] Upgrading pip...
    python -m pip install --upgrade pip

    REM fix filename if needed
    if exist "requirments.txt" ren "requirments.txt" "requirements.txt"

    if exist "requirements.txt" (
        echo [SET] Installing requirements...
        python -m pip install -r requirements.txt
    ) else (
        echo [WARN] requirements.txt not found; continuing without base deps.
    )

    REM optional: extras for your team
    REM python -m pip install trimesh pyvista pyvistaqt

    echo bootstrapped> ".venv_bootstrapped"
)

REM ===== run the app (module form) =====
echo [RUN] Starting application...
python -m app.main
set "EXITCODE=%ERRORLEVEL%"

echo [INFO] App exited with code %EXITCODE%.
pause
exit /b %EXITCODE%
