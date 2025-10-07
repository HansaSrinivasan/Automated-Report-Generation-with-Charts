@echo off
echo Starting Automated Report Generation System...
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found. Please run setup.bat first.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if requirements are installed
echo Checking dependencies...
python -c "import streamlit, pandas, openai" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
)

REM Start the application
echo Starting Streamlit application...
echo.
echo The application will open in your default web browser.
echo Press Ctrl+C to stop the application.
echo.
streamlit run app.py

pause

