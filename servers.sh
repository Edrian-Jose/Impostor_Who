#!/bin/bash
# Impostor Who? Server Manager
# Usage: ./servers.sh [start|stop]

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
GRAY='\033[0;37m'
NC='\033[0m' # No Color

# Get repository root
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Function to start servers
start_servers() {
    echo -e "${CYAN}Starting Impostor Who? servers...${NC}"
    echo ""

    # Check backend dependencies
    if [ ! -f "$REPO_ROOT/backend/requirements.txt" ]; then
        echo -e "${RED}ERROR: Backend not set up.${NC}"
        exit 1
    fi

    # Install frontend dependencies if needed
    if [ ! -d "$REPO_ROOT/frontend/node_modules" ]; then
        echo -e "${YELLOW}Installing frontend dependencies...${NC}"
        cd "$REPO_ROOT/frontend"
        npm install
        cd "$REPO_ROOT"
    fi

    # Check if virtual environment exists
    if [ ! -d "$REPO_ROOT/.venv" ]; then
        echo -e "${RED}ERROR: Virtual environment not found.${NC}"
        echo -e "${YELLOW}Please run ./setup.sh first to create the virtual environment.${NC}"
        exit 1
    fi

    # Start backend in background (using virtual environment)
    echo -e "${GREEN}Starting backend server on port 3000...${NC}"
    cd "$REPO_ROOT/backend"
    source "$REPO_ROOT/.venv/bin/activate"
    python main.py > backend.log 2>&1 &
    BACKEND_PID=$!
    echo $BACKEND_PID > "$REPO_ROOT/.backend.pid"
    deactivate
    cd "$REPO_ROOT"

    sleep 3

    # Start frontend in background
    echo -e "${GREEN}Starting frontend server on port 3001...${NC}"
    cd "$REPO_ROOT/frontend"
    npm run dev > frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo $FRONTEND_PID > "$REPO_ROOT/.frontend.pid"
    cd "$REPO_ROOT"

    sleep 3

    # Display info
    echo ""
    echo -e "${CYAN}================================================${NC}"
    echo -e "${GREEN}  Impostor Who? Servers Started!${NC}"
    echo -e "${CYAN}================================================${NC}"
    echo ""
    echo -e "${YELLOW}Backend:  http://localhost:3000${NC}"
    echo -e "${YELLOW}Frontend: http://localhost:3001${NC}"
    echo ""

    # Get local IP
    LOCAL_IP=""

    # Detect OS type
    OS_TYPE="$(uname -s 2>/dev/null || echo 'Unknown')"

    case "$OS_TYPE" in
        Linux*)
            # Linux: Try hostname -I first
            LOCAL_IP=$(hostname -I 2>/dev/null | awk '{print $1}')
            if [ -z "$LOCAL_IP" ]; then
                # Fallback: try ip route
                LOCAL_IP=$(ip route get 1.1.1.1 2>/dev/null | awk '{print $7; exit}')
            fi
            ;;
        Darwin*)
            # macOS: Try ipconfig
            LOCAL_IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null)
            ;;
        MINGW*|MSYS*|CYGWIN*)
            # Windows (Git Bash/MSYS/Cygwin): Parse ipconfig output
            LOCAL_IP=$(ipconfig 2>/dev/null | grep -A 5 "Wireless LAN adapter Wi-Fi\|Ethernet adapter" | grep "IPv4" | head -1 | sed 's/.*: //' | tr -d '\r')
            if [ -z "$LOCAL_IP" ]; then
                # Alternative: try to find any IPv4 address that's not 127.0.0.1
                LOCAL_IP=$(ipconfig 2>/dev/null | grep "IPv4" | grep -v "127.0.0.1" | head -1 | sed 's/.*: //' | tr -d '\r')
            fi
            ;;
        *)
            LOCAL_IP=""
            ;;
    esac

    if [ -n "$LOCAL_IP" ]; then
        echo -e "${CYAN}Share with friends: http://$LOCAL_IP:3001${NC}"
    else
        echo -e "${CYAN}Share with friends: http://[YOUR_LOCAL_IP]:3001${NC}"
    fi

    echo ""
    echo -e "${GRAY}To stop servers, run: ./servers.sh stop${NC}"
    echo -e "${GRAY}Servers running in background - check backend.log and frontend.log for output${NC}"
    echo ""
}

# Function to stop servers
stop_servers() {
    echo -e "${CYAN}Stopping Impostor Who? servers...${NC}"
    echo ""

    # Try to stop using saved PIDs first
    if [ -f "$REPO_ROOT/.backend.pid" ]; then
        BACKEND_PID=$(cat "$REPO_ROOT/.backend.pid")
        if ps -p $BACKEND_PID > /dev/null 2>&1; then
            echo -e "${YELLOW}Stopping backend process (PID: $BACKEND_PID)...${NC}"
            kill $BACKEND_PID 2>/dev/null || kill -TERM $BACKEND_PID 2>/dev/null
            sleep 1
            # Check if still running, then force kill
            if ps -p $BACKEND_PID > /dev/null 2>&1; then
                kill -9 $BACKEND_PID 2>/dev/null || true
            fi
            echo -e "${GREEN}Backend stopped.${NC}"
        fi
        rm -f "$REPO_ROOT/.backend.pid"
    fi

    if [ -f "$REPO_ROOT/.frontend.pid" ]; then
        FRONTEND_PID=$(cat "$REPO_ROOT/.frontend.pid")
        if ps -p $FRONTEND_PID > /dev/null 2>&1; then
            echo -e "${YELLOW}Stopping frontend process (PID: $FRONTEND_PID)...${NC}"
            kill $FRONTEND_PID 2>/dev/null || kill -TERM $FRONTEND_PID 2>/dev/null
            sleep 1
            # Check if still running, then force kill
            if ps -p $FRONTEND_PID > /dev/null 2>&1; then
                kill -9 $FRONTEND_PID 2>/dev/null || true
            fi
            echo -e "${GREEN}Frontend stopped.${NC}"
        fi
        rm -f "$REPO_ROOT/.frontend.pid"
    fi

    # Fallback: Find and kill processes on ports (best effort, no admin required)
    # Backend on port 3000
    if command -v lsof &> /dev/null; then
        BACKEND_PIDS=$(lsof -ti:3000 2>/dev/null || true)
        if [ -n "$BACKEND_PIDS" ]; then
            for pid in $BACKEND_PIDS; do
                echo -e "${YELLOW}Stopping backend process (PID: $pid) on port 3000...${NC}"
                kill $pid 2>/dev/null || kill -TERM $pid 2>/dev/null || true
                sleep 1
                if ps -p $pid > /dev/null 2>&1; then
                    kill -9 $pid 2>/dev/null || true
                fi
            done
            echo -e "${GREEN}Backend stopped.${NC}"
        else
            echo -e "${GRAY}No process found on port 3000${NC}"
        fi
    fi

    # Frontend on port 3001
    if command -v lsof &> /dev/null; then
        FRONTEND_PIDS=$(lsof -ti:3001 2>/dev/null || true)
        if [ -n "$FRONTEND_PIDS" ]; then
            for pid in $FRONTEND_PIDS; do
                echo -e "${YELLOW}Stopping frontend process (PID: $pid) on port 3001...${NC}"
                kill $pid 2>/dev/null || kill -TERM $pid 2>/dev/null || true
                sleep 1
                if ps -p $pid > /dev/null 2>&1; then
                    kill -9 $pid 2>/dev/null || true
                fi
            done
            echo -e "${GREEN}Frontend stopped.${NC}"
        else
            echo -e "${GRAY}No process found on port 3001${NC}"
        fi
    fi

    # Note: Removed netstat fallback as it often requires admin on Windows

    echo ""
    echo -e "${GREEN}All servers stopped.${NC}"
    echo -e "${GRAY}If servers are still running, you can close the terminal windows manually.${NC}"
}

# Main script logic
case "$1" in
    start)
        start_servers
        ;;
    stop)
        stop_servers
        ;;
    restart)
        stop_servers
        echo ""
        start_servers
        ;;
    *)
        echo "Impostor Who? Server Manager"
        echo ""
        echo "Usage: $0 {start|stop|restart}"
        echo ""
        echo "  start   - Start both backend and frontend servers"
        echo "  stop    - Stop all running servers"
        echo "  restart - Stop and start servers"
        echo ""
        exit 1
        ;;
esac
