@echo off
REM Instant Analysis Backend Startup Script for Windows

echo Creating virtual environment if it doesn't exist...
if not exist venv (
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting backend server on http://127.0.0.1:8000
echo Swagger UI: http://127.0.0.1:8000/docs
echo.
python -m uvicorn app.main:app --reload --port 8000
