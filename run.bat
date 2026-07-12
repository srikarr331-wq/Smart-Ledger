@echo off
REM Smart Digital Ledger - Quick Start Script (Windows)
REM This script starts both backend and frontend

title Smart Digital Ledger - Application Server

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if dependencies are installed
pip list | find "fastapi" >nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
)

REM Create two command windows
echo.
echo ============================================
echo  Smart Digital Ledger - Starting...
echo ============================================
echo.
echo Starting Backend API (FastAPI) on port 8000...
echo.
start "Smart Ledger - Backend API" cmd /k "python -m uvicorn api.main:app --reload"

timeout /t 3

echo.
echo Starting Frontend (Streamlit) on port 8501...
echo.
start "Smart Ledger - Frontend UI" cmd /k "streamlit run app.py"

echo.
echo ============================================
echo  ✅ Application Started!
echo ============================================
echo.
echo Backend API: http://127.0.0.1:8000
echo API Docs: http://127.0.0.1:8000/docs
echo Frontend: http://localhost:8501
echo.
echo Keep both windows open while using the app.
echo Press Ctrl+C in each window to stop.
echo.
pause
