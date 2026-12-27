@echo off
SETLOCAL EnableDelayedExpansion
title Resume Copilot Fullstack Launcher

echo ====================================================================
echo                 INTELLECTUAL RESUME COPILOT LAUNCHER                
echo ====================================================================
echo.
echo [1/4] Verifying environment dependencies...

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in your system PATH.
    echo Please install Python 3.10+ and try again.
    pause
    exit /b 1
)

:: Check Node
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed or not in your system PATH.
    echo Please install Node.js LTS version recommended and try again.
    pause
    exit /b 1
)

echo [OK] Python and Node.js verified successfully.
echo.
echo [2/4] Setting up Backend Service with pip dependencies...

cd backend

:: Create Virtual Environment if not exists
if not exist .venv\Scripts\activate.bat (
    echo Creating Python virtual environment...
    python -m venv .venv
)

:: Activate and Install Requirements
echo Activating virtual environment and installing packages...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install backend dependencies.
    cd ..
    pause
    exit /b 1
)
cd ..

echo [OK] Backend environment successfully configured.
echo.
echo [3/4] Setting up Frontend Service (npm install)...

cd frontend
echo Installing node modules (this may take a minute)...
call npm install
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install frontend node packages.
    cd ..
    pause
    exit /b 1
)
cd ..

echo [OK] Frontend packages successfully installed.
echo.
echo [4/4] Concurrently launching servers...

:: Launch Backend Server in a new window
echo Launching FastAPI Server on http://127.0.0.1:8000 ...
start "Resume Copilot - FastAPI Backend" cmd /k "cd backend && .venv\Scripts\activate.bat && python main.py"

:: Launch Frontend Server in a new window
echo Launching React/Vite Dev Server on http://localhost:5173 ...
start "Resume Copilot - React Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ====================================================================
echo  🚀 Servers are starting!
echo  🌏 Dynamic browser redirection in progress...
echo ====================================================================
echo.
timeout /t 3 /nobreak >nul
start http://localhost:5173/
echo All systems operational. Keep the backend and frontend command windows open.
echo.
pause
