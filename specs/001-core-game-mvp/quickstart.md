# Quickstart: Impostor Who? MVP

Get the game running on your local network in under 5 minutes.

## Prerequisites

- Python 3.11+ installed
- Node.js 18+ installed
- Devices on the same local network (WiFi or LAN)

## Quick Start (Recommended)

From the repository root:

```powershell
# Start both servers
.\start-servers.ps1

# When done playing
.\stop-servers.ps1
```

Both scripts are in the repository root.

## Manual Start

### 1. Start the Backend

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (first time only)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies (first time only)
pip install fastapi uvicorn websockets pydantic

# Start the server
python main.py
```

The server will display your local IP address (e.g., `192.168.1.100`) and run on port 8080.

## 2. Start the Frontend

```bash
# In a new terminal, navigate to frontend directory
cd frontend

# Install dependencies (first time only)
npm install

# Start development server
npm run dev
```

Frontend will be available at `http://localhost:5173` (development).

## 3. Play the Game

### As Host

1. Open browser to `http://localhost:5173` (or your IP if on another device)
2. Click "Create Game"
3. Enter your name
4. Share the displayed game code and URL with friends

### As Player

1. Open browser to the URL the host shared (e.g., `http://192.168.1.100:5173`)
2. Enter the 4-letter game code
3. Enter your name
4. Wait in lobby for host to start

### Playing

1. **Word Reveal**: See your word (or "IMPOSTOR" if you're it)
2. **Clue Round**: Give clues when it's your turn
3. **Voting**: Vote for who you think is the impostor
4. **Reveal**: See the results!
5. **Play Again**: Host can restart for another round

## Development Tips

### Backend Hot Reload

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend Proxy (optional)

If running frontend on a different port, configure Vite proxy in `vite.config.js`:

```javascript
export default defineConfig({
  server: {
    proxy: {
      '/api': 'http://localhost:8000',
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true
      }
    }
  }
})
```

### Testing with Multiple Players

- Use multiple browser tabs
- Use phone + laptop on same WiFi
- Use browser incognito windows for different "players"

## Reconnection Support

If you disconnect (close browser, network issue, etc.), the game automatically detects your device and offers to reconnect when you return.

**How it works**:
- Device ID stored in browser localStorage
- Rejoin at any game phase (lobby, clues, voting, reveal)
- Your role and progress are preserved

**To test**:
1. Join a game on your phone
2. Close the browser tab mid-game
3. Reopen the site
4. Click "Rejoin" when prompted

## Troubleshooting

### "Connection refused" on other devices

- Ensure backend is running with `--host 0.0.0.0`
- Check firewall allows port 8080
- Verify devices are on same network

### WebSocket disconnects

- Check browser console for errors
- Ensure backend didn't crash (check terminal)
- Refresh the page to reconnect

### "Name already taken"

- Choose a different name
- Previous session may not have cleaned up (restart backend)

## File Structure Reference

```
backend/
├── main.py      # FastAPI app, routes, WebSocket
├── game.py      # Game logic
├── models.py    # Pydantic models
└── words.py     # Word lists

frontend/
├── src/
│   ├── views/       # Page components
│   ├── components/  # Reusable UI
│   ├── stores/      # Pinia state
│   └── composables/ # WebSocket hook
└── ...
```
