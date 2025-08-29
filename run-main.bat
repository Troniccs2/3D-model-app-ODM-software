setlocal enabledelayedexpansion

REM --- Try PATH first ---
for /f "delims=" %%i in ('where python 2^>nul') do (
    set "PYTHON=%%i"
    goto found
)

for /f "delims=" %%i in ('where py 2^>nul') do (
    set "PYTHON=%%i"
    goto found
)

REM --- If not in PATH, search common install locations ---
set "searchPaths=C:\Users\%USERNAME%\AppData\Local\Programs\Python C:\Program Files\Python C:\Program Files (x86)\Python C:\Program Files (x86)\Microsoft Visual Studio\Shared"

for %%d in (%searchPaths%) do (
    if exist "%%d" (
        for /r "%%d" %%f in (python.exe) do (
            set "PYTHON=%%f"
            goto found
        )
    )
)

echo Python could not be found on this system.
pause
exit /b 1

:found
echo Using Python at: !PYTHON!

REM --- Create and activate a virtual environment ---
"!PYTHON!" -m venv venv
if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment could not be created.
    pause
    exit /b 1
)
call "venv\Scripts\activate.bat"

echo Virtual environment 'venv' has been activated.

REM --- Run main script and install dependencies inside the venv ---
"!PYTHON!" "%~dp0main.py"
pause
echo off

echo Upgrading pip...
python -m pip install --upgrade pip

echo Installing requirements from requirments.txt...
python -m pip install -r requirments.txt

echo Installing PyQt5, trimesh, pyvista, and pyvistaqt...
python -m pip install PyQt5 trimesh pyvista pyvistaqt

pause