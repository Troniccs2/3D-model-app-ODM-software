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
"!PYTHON!" "%~dp0main.py"
pause
echo off
python -m pip install --upgrade pip
python -m pip install -r requirments.txt
python -m pip install PyQt5 trimesh pyvista pyvistaqt
pause