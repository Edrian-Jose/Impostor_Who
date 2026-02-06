#!/bin/bash
# Impostor Who? Setup Script for Ubuntu 24.04 LTS
# This script installs all dependencies and sets up the environment

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Get repository root
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${CYAN}================================================${NC}"
echo -e "${CYAN}  Impostor Who? Setup for Ubuntu 24.04 LTS${NC}"
echo -e "${CYAN}================================================${NC}"
echo ""

# Check if running on Ubuntu
if [ -f /etc/lsb-release ]; then
    source /etc/lsb-release
    echo -e "${GREEN}Detected: $DISTRIB_DESCRIPTION${NC}"
else
    echo -e "${YELLOW}Warning: This script is designed for Ubuntu 24.04 LTS${NC}"
fi
echo ""

# Check Python3
echo -e "${CYAN}[1/5] Checking Python3...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${YELLOW}Python3 not found. Installing Python3...${NC}"
    sudo apt update
    sudo apt install -y python3 python3-pip python3-venv

    if [ $? -ne 0 ]; then
        echo -e "${RED}ERROR: Failed to install Python3${NC}"
        exit 1
    fi
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✓ Python3 found: $PYTHON_VERSION${NC}"
echo ""

# Check pip3
if ! command -v pip3 &> /dev/null; then
    echo -e "${YELLOW}pip3 not found. Installing pip3...${NC}"
    sudo apt update
    sudo apt install -y python3-pip

    if [ $? -ne 0 ]; then
        echo -e "${RED}ERROR: Failed to install pip3${NC}"
        exit 1
    fi
fi
echo -e "${GREEN}✓ pip3 found${NC}"
echo ""

# Install Node.js and npm if not installed
echo -e "${CYAN}[2/5] Checking Node.js and npm...${NC}"
if ! command -v node &> /dev/null || ! command -v npm &> /dev/null; then
    echo -e "${YELLOW}Node.js or npm not found. Installing Node.js 18 LTS...${NC}"
    echo ""

    # Add NodeSource repository for Node.js 18.x
    echo -e "${YELLOW}Adding NodeSource repository...${NC}"
    curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -

    if [ $? -ne 0 ]; then
        echo -e "${RED}ERROR: Failed to add NodeSource repository${NC}"
        exit 1
    fi

    # Install Node.js
    echo -e "${YELLOW}Installing Node.js...${NC}"
    sudo apt install -y nodejs

    if [ $? -ne 0 ]; then
        echo -e "${RED}ERROR: Failed to install Node.js${NC}"
        exit 1
    fi

    echo -e "${GREEN}✓ Node.js installed successfully${NC}"
else
    echo -e "${GREEN}✓ Node.js and npm already installed${NC}"
fi

NODE_VERSION=$(node --version 2>&1)
NPM_VERSION=$(npm --version 2>&1)
echo -e "${GREEN}  Node.js: $NODE_VERSION${NC}"
echo -e "${GREEN}  npm: $NPM_VERSION${NC}"
echo ""

# Create Python virtual environment
echo -e "${CYAN}[3/5] Creating Python virtual environment...${NC}"
cd "$REPO_ROOT"

if [ -d ".venv" ]; then
    echo -e "${YELLOW}Virtual environment already exists. Removing old one...${NC}"
    rm -rf .venv
fi

python3 -m venv .venv

if [ $? -ne 0 ]; then
    echo -e "${RED}ERROR: Failed to create virtual environment${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Virtual environment created at .venv${NC}"
echo ""

# Install backend dependencies
echo -e "${CYAN}[4/5] Installing backend dependencies...${NC}"
cd "$REPO_ROOT/backend"

# Activate virtual environment and install dependencies
source "$REPO_ROOT/.venv/bin/activate"

pip install --upgrade pip
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo -e "${RED}ERROR: Failed to install backend dependencies${NC}"
    deactivate
    exit 1
fi

deactivate
echo -e "${GREEN}✓ Backend dependencies installed${NC}"
echo ""

# Install frontend dependencies
echo -e "${CYAN}[5/5] Installing frontend dependencies...${NC}"
cd "$REPO_ROOT/frontend"

npm install

if [ $? -ne 0 ]; then
    echo -e "${RED}ERROR: Failed to install frontend dependencies${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Frontend dependencies installed${NC}"
echo ""

# Setup complete
cd "$REPO_ROOT"
echo -e "${CYAN}================================================${NC}"
echo -e "${GREEN}  Setup Complete!${NC}"
echo -e "${CYAN}================================================${NC}"
echo ""
echo -e "${YELLOW}To start the servers, run:${NC}"
echo -e "  ${CYAN}./servers.sh start${NC}"
echo ""
echo -e "${YELLOW}To stop the servers, run:${NC}"
echo -e "  ${CYAN}./servers.sh stop${NC}"
echo ""
echo -e "${YELLOW}Note:${NC}"
echo -e "  - Backend will run on port 3000"
echo -e "  - Frontend will run on port 3001"
echo -e "  - Make sure these ports are open in your firewall"
echo ""
