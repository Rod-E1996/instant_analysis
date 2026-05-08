@echo off
REM Run tests for Instant Analysis Backend

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Running tests...
echo.
pytest app/tests/ -v --tb=short

echo.
echo Running tests with coverage...
echo.
pytest app/tests/ --cov=app --cov-report=term-missing
