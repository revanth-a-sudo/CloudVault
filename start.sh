#!/bin/bash

# CloudVault Quick Start Script
# This script helps you quickly start the CloudVault application

echo "======================================"
echo "  CloudVault - Quick Start"
echo "======================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if MySQL is running
echo -e "${YELLOW}Checking MySQL status...${NC}"
if sudo systemctl is-active --quiet mysql; then
    echo -e "${GREEN}✓ MySQL is running${NC}"
else
    echo -e "${RED}✗ MySQL is not running${NC}"
    echo -e "${YELLOW}Attempting to start MySQL...${NC}"
    
    # Try system MySQL
    if sudo systemctl start mysql 2>/dev/null; then
        echo -e "${GREEN}✓ MySQL started successfully${NC}"
    # Try XAMPP
    elif sudo /opt/lampp/lampp startmysql 2>/dev/null; then
        echo -e "${GREEN}✓ XAMPP MySQL started successfully${NC}"
    else
        echo -e "${RED}✗ Could not start MySQL${NC}"
        echo -e "${YELLOW}Please start MySQL manually:${NC}"
        echo "  - For system MySQL: sudo systemctl start mysql"
        echo "  - For XAMPP: sudo /opt/lampp/lampp startmysql"
        exit 1
    fi
fi
echo ""

# Check if database exists
echo -e "${YELLOW}Checking database...${NC}"
if mysql -u root -e "USE cloudvault_db;" 2>/dev/null; then
    echo -e "${GREEN}✓ Database 'cloudvault_db' exists${NC}"
else
    echo -e "${YELLOW}Database not found. Creating database...${NC}"
    if [ -f "setup_database.sql" ]; then
        mysql -u root < setup_database.sql 2>/dev/null
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✓ Database created successfully${NC}"
        else
            echo -e "${RED}✗ Failed to create database${NC}"
            echo -e "${YELLOW}Please run: mysql -u root -p < setup_database.sql${NC}"
            exit 1
        fi
    else
        echo -e "${RED}✗ setup_database.sql not found${NC}"
        exit 1
    fi
fi
echo ""

# Check Python dependencies
echo -e "${YELLOW}Checking Python dependencies...${NC}"
if python3 -c "import flask, mysql.connector" 2>/dev/null; then
    echo -e "${GREEN}✓ Python dependencies installed${NC}"
else
    echo -e "${YELLOW}Installing Python dependencies...${NC}"
    pip3 install -r requirements.txt
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Dependencies installed${NC}"
    else
        echo -e "${RED}✗ Failed to install dependencies${NC}"
        exit 1
    fi
fi
echo ""

# Create uploads directory
if [ ! -d "uploads" ]; then
    echo -e "${YELLOW}Creating uploads directory...${NC}"
    mkdir -p uploads
    echo -e "${GREEN}✓ Uploads directory created${NC}"
    echo ""
fi

# Start the application
echo -e "${GREEN}======================================"
echo "  Starting CloudVault..."
echo "======================================${NC}"
echo ""
echo -e "${BLUE}Application will be available at:${NC}"
echo -e "${GREEN}  http://localhost:5001${NC}"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop the server${NC}"
echo ""

# Run the Flask app
python3 app.py
