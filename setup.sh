#!/bin/bash
# Impostor Who? Setup Script for CentOS 7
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
echo -e "${CYAN}  Impostor Who? Setup for CentOS 7${NC}"
echo -e "${CYAN}================================================${NC}"
echo ""

# Check if running on CentOS/RHEL
if [ -f /etc/redhat-release ]; then
    echo -e "${GREEN}Detected: $(cat /etc/redhat-release)${NC}"
else
    echo -e "${YELLOW}Warning: This script is designed for CentOS 7${NC}"
fi
echo ""

# Check Python3
echo -e "${CYAN}[1/5] Checking Python3...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}ERROR: python3 not found. Please install Python 3.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✓ Python3 found: $PYTHON_VERSION${NC}"
echo ""

# Check pip3
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}ERROR: pip3 not found. Please install pip3.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ pip3 found${NC}"
echo ""

# Install Node.js and npm if not installed
echo -e "${CYAN}[2/5] Checking Node.js and npm...${NC}"
if ! command -v node &> /dev/null || ! command -v npm &> /dev/null; then
    echo -e "${YELLOW}Node.js or npm not found. Installing Node.js 16 LTS...${NC}"
    echo -e "${YELLOW}Note: Using Node.js 16 for CentOS 7 compatibility (glibc 2.17)${NC}"
    echo ""

    # Add NodeSource repository for Node.js 16.x
    echo -e "${YELLOW}Adding NodeSource repository...${NC}"
    curl -fsSL https://rpm.nodesource.com/setup_16.x | sudo bash -

    if [ $? -ne 0 ]; then
        echo -e "${RED}ERROR: Failed to add NodeSource repository${NC}"
        exit 1
    fi

    # Install Node.js
    echo -e "${YELLOW}Installing Node.js...${NC}"
    sudo yum install -y nodejs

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
