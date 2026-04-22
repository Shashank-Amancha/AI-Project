@echo off
echo =============================================
echo   CollegeAMS - Attendance Management System
echo =============================================
echo.

REM Try py launcher first (standard Python install)
where py >nul 2>&1
if %errorlevel% == 0 (
    echo Using Python Launcher...
    py -m pip install matplotlib numpy --quiet
    py main.py
    goto end
)

REM Try python3
where python3 >nul 2>&1
if %errorlevel% == 0 (
    echo Using python3...
    python3 -m pip install matplotlib numpy --quiet
    python3 main.py
    goto end
)

REM Try python
where python >nul 2>&1
if %errorlevel% == 0 (
    echo Using python...
    python -m pip install matplotlib numpy --quiet
    python main.py
    goto end
)

echo ERROR: Python not found. Please install Python from https://python.org
pause

:end
