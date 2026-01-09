#!/bin/bash

# CircuitIQ Backend Startup Script
# This script checks dependencies and starts the FastAPI backend

set -e  # Exit on error

echo "=================================="
echo "🚀 CircuitIQ Backend Startup"
echo "=================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if Python is installed
echo -e "${BLUE}📋 Checking Python...${NC}"
if ! command -v python &> /dev/null && ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python is not installed. Please install Python 3.11+${NC}"
    exit 1
fi

PYTHON_CMD=$(command -v python3 || command -v python)
echo -e "${GREEN}✅ Python found: $PYTHON_CMD${NC}"
echo ""

# Check Python version
PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
echo -e "${BLUE}📋 Python version: $PYTHON_VERSION${NC}"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found${NC}"
    echo -e "${BLUE}📦 Creating virtual environment...${NC}"
    $PYTHON_CMD -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
    echo ""
fi

# Activate virtual environment
echo -e "${BLUE}🔄 Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "${GREEN}✅ Virtual environment activated${NC}"
echo ""

# Check if requirements are installed
echo -e "${BLUE}📦 Checking dependencies...${NC}"
if ! $PYTHON_CMD -c "import fastapi" &> /dev/null; then
    echo -e "${YELLOW}⚠️  Dependencies not installed${NC}"
    echo -e "${BLUE}📦 Installing requirements...${NC}"
    pip install -r requirements.txt
    echo -e "${GREEN}✅ Dependencies installed${NC}"
    echo ""
else
    echo -e "${GREEN}✅ Dependencies already installed${NC}"
    echo ""
fi

# Check if Playwright is installed
echo -e "${BLUE}🌐 Checking Playwright browsers...${NC}"
if ! playwright show-trace &> /dev/null; then
    echo -e "${YELLOW}⚠️  Playwright not found, installing...${NC}"
    pip install playwright
fi

# Check if Chromium is installed
CHROMIUM_CHECK=$(playwright show-all-browsers 2>&1 || echo "not_installed")
if [[ $CHROMIUM_CHECK == *"chromium"* ]]; then
    echo -e "${GREEN}✅ Playwright Chromium already installed${NC}"
else
    echo -e "${YELLOW}⚠️  Chromium not installed${NC}"
    echo -e "${BLUE}🌐 Installing Playwright Chromium browser...${NC}"
    playwright install chromium
    echo -e "${GREEN}✅ Chromium installed successfully${NC}"
fi
echo ""

# Check if .env file exists
echo -e "${BLUE}🔍 Checking configuration...${NC}"
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  .env file not found${NC}"
    echo -e "${BLUE}📝 Creating .env from .env.example...${NC}"
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${GREEN}✅ .env file created${NC}"
        echo -e "${YELLOW}⚠️  Please configure your API keys in .env${NC}"
        echo ""
    else
        echo -e "${RED}❌ .env.example not found${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✅ Configuration file exists${NC}"
fi
echo ""

# Check if database needs to be initialized
if [ ! -f "circuitiq.db" ]; then
    echo -e "${YELLOW}📊 Database not found - will be created on startup${NC}"
    echo ""
fi

# Display configuration summary
echo -e "${BLUE}=================================="
echo -e "📋 Configuration Summary"
echo -e "==================================${NC}"
echo -e "Python: ${GREEN}$PYTHON_VERSION${NC}"
echo -e "Virtual Env: ${GREEN}Active${NC}"
echo -e "Dependencies: ${GREEN}Installed${NC}"
echo -e "Playwright: ${GREEN}Ready${NC}"
echo ""

# Start the application
echo -e "${BLUE}=================================="
echo -e "🚀 Starting CircuitIQ Backend"
echo -e "==================================${NC}"
echo ""
echo -e "${GREEN}Server will start at: http://localhost:8000${NC}"
echo -e "${GREEN}API Docs: http://localhost:8000/docs${NC}"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop the server${NC}"
echo ""

# Run the application
$PYTHON_CMD -m app.main
