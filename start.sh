#!/bin/bash

echo "========================================"
echo "  Video Player Tool - Quick Start"
echo "========================================"
echo ""

# Check if Node.js is installed
if command -v node &> /dev/null; then
    echo "[Node.js detected]"
    echo ""
    echo "Checking dependencies..."
    
    if [ ! -d "node_modules" ]; then
        echo "Installing dependencies..."
        npm install
    fi
    
    echo ""
    echo "Starting Node.js server..."
    echo "Server will be available at: http://localhost:3000"
    echo "Press Ctrl+C to stop the server"
    echo ""
    npm start
    exit 0
fi

# Check if Python is installed
if command -v python3 &> /dev/null; then
    echo "[Python detected]"
    echo ""
    echo "Checking dependencies..."
    
    python3 -c "import flask" 2>/dev/null
    if [ $? -ne 0 ]; then
        echo "Installing dependencies..."
        pip3 install -r requirements.txt
    fi
    
    echo ""
    echo "Starting Python server..."
    echo "Server will be available at: http://localhost:3000"
    echo "Press Ctrl+C to stop the server"
    echo ""
    python3 server.py
    exit 0
fi

echo "ERROR: Neither Node.js nor Python found!"
echo "Please install Node.js from: https://nodejs.org/"
echo "Or Python from: https://www.python.org/"
