#!/bin/bash

# CloudVault Setup Script
# This script automates the setup process for CloudVault

echo "======================================"
echo "  CloudVault Setup Script"
echo "======================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if MySQL is installed
echo -e "${YELLOW}[1/5] Checking MySQL installation...${NC}"
if ! command -v mysql &> /dev/null; then
    echo -e "${RED}✗ MySQL is not installed. Please install MySQL first.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ MySQL is installed${NC}"
echo ""

# Check if MySQL service is running
echo -e "${YELLOW}[2/5] Checking MySQL service status...${NC}"
if sudo systemctl is-active --quiet mysql; then
    echo -e "${GREEN}✓ MySQL service is running${NC}"
else
    echo -e "${YELLOW}MySQL service is not running. Starting MySQL...${NC}"
    sudo systemctl start mysql
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ MySQL service started successfully${NC}"
    else
        echo -e "${RED}✗ Failed to start MySQL service${NC}"
        exit 1
    fi
fi
echo ""

# Install Python dependencies
echo -e "${YELLOW}[3/5] Installing Python dependencies...${NC}"
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Python dependencies installed${NC}"
    else
        echo -e "${RED}✗ Failed to install Python dependencies${NC}"
        exit 1
    fi
else
    echo -e "${RED}✗ requirements.txt not found${NC}"
    exit 1
fi
echo ""

# Setup database
echo -e "${YELLOW}[4/5] Setting up database...${NC}"
if [ -f "setup_database.sql" ]; then
    echo "Please enter your MySQL root password (press Enter if no password):"
    mysql -u root -p < setup_database.sql
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Database setup completed${NC}"
    else
        echo -e "${RED}✗ Database setup failed${NC}"
        echo -e "${YELLOW}Trying without password...${NC}"
        mysql -u root < setup_database.sql
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✓ Database setup completed${NC}"
        else
            echo -e "${RED}✗ Database setup failed${NC}"
            exit 1
        fi
    fi
else
    echo -e "${RED}✗ setup_database.sql not found${NC}"
    exit 1
fi
echo ""

# Create uploads directory
echo -e "${YELLOW}[5/5] Creating uploads directory...${NC}"
mkdir -p uploads
echo -e "${GREEN}✓ Uploads directory created${NC}"
echo ""

# Display success message
echo -e "${GREEN}======================================"
echo "  Setup completed successfully! ✓"
echo "======================================${NC}"
echo ""
echo "To start the application, run:"
echo -e "${YELLOW}  python app.py${NC}"
echo ""
echo "Then open your browser and navigate to:"
echo -e "${YELLOW}  http://localhost:5001${NC}"
echo ""
