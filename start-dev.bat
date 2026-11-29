@echo off
setlocal

set "ROOT=%~dp0"

if not exist "%ROOT%.venv\Scripts\python.exe" (
    echo Backend virtual environment not found: "%ROOT%.venv\Scripts\python.exe"
    echo Create it and install the project dependencies before running this launcher.
    pause
    exit /b 1
)

if not exist "%ROOT%frontend\node_modules" (
    echo Frontend dependencies not found: "%ROOT%frontend\node_modules"
    echo Run "npm install" from the frontend folder before running this launcher.
    pause
    exit /b 1
)

start "Moolya Backend" /D "%ROOT%" cmd /k ".venv\Scripts\python.exe -m uvicorn moolya.main:app --reload --host 127.0.0.1 --port 8000"
start "Moolya Frontend" /D "%ROOT%frontend" cmd /k "npm run dev"

echo Backend:  http://127.0.0.1:8000
echo Frontend: http://localhost:3000
