@echo off
REM CircuitIQ Backend Startup Script for Windows
REM This script checks dependencies and starts the FastAPI backend

echo ==================================
echo CircuitIQ Backend Startup
echo ==================================
echo.

REM Check if Python is installed
echo Checking Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed. Please install Python 3.11+
    exit /b 1
)
echo Python found
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo Virtual environment activated
echo.

REM Check if requirements are installed
echo Checking dependencies...
python -c "import fastapi" >nul 2>&1
if %errorlevel% neq 0 (
    echo Dependencies not installed
    echo Installing requirements...
    pip install -r requirements.txt
    echo Dependencies installed
    echo.
) else (
    echo Dependencies already installed
    echo.
)

REM Check and install Playwright
echo Checking Playwright browsers...
playwright show-trace >nul 2>&1
if %errorlevel% neq 0 (
    echo Playwright not found, installing...
    pip install playwright
)

REM Install Chromium
echo Installing Playwright Chromium browser...
playwright install chromium
echo Chromium installed successfully
echo.

REM Check if .env file exists
echo Checking configuration...
if not exist ".env" (
    echo .env file not found
    if exist ".env.example" (
        echo Creating .env from .env.example...
        copy .env.example .env
        echo .env file created
        echo Please configure your API keys in .env
        echo.
    ) else (
        echo Error: .env.example not found
        exit /b 1
    )
) else (
    echo Configuration file exists
)
echo.

REM Start the application
echo ==================================
echo Starting CircuitIQ Backend
echo ==================================
echo.
echo Server will start at: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

REM Run the application
python -m app.main
