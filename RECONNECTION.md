# Reconnection & Persistence System

## Overview

The game now includes robust reconnection and persistence features that allow players (including the host) to rejoin games after disconnection.

## Key Features

### 1. Device-Based Reconnection
- Each device gets a unique UUID stored in browser localStorage
- Players are identified by device ID, allowing seamless rejoin
- Works across page refreshes, browser closes, and network interruptions

### 2. SQLite Database Persistence
- All game state saved to `impostor_who.db` in real-time
- Survives server restarts (if needed)
- Tables: games, players, clues, votes

### 3. Disconnection Handling

#### Immediate (< 30 seconds)
- Player marked as "offline" in player list (grayed out)
- Player slot preserved
- Game continues for connected players
- Host shown warning: "Host disconnected. They have 30 seconds to rejoin..."

#### After 30 Seconds
- **Non-host players**: Permanently removed, game continues if ≥ 3 players
- **Host**: Game ends for all players
- **During turn**: Turn automatically skipped with "(disconnected)" clue
- **< 3 players**: Game automatically ends

### 4. Auto-Skip Disconnected Turns
- If it's a disconnected player's turn, game waits 30 seconds
- After timeout: Turn skipped with placeholder clue
- Next player's turn begins automatically
- Prevents game from blocking indefinitely

## How It Works

### Player Joins
1. Device ID generated/retrieved from localStorage
2. Sent to backend with name and game code
3. Backend checks if device ID exists in game
4. If exists: Reconnection (full state restored)
5. If new: Normal join

### Player Disconnects
1. WebSocket closes
2. Backend marks player as `is_connected: false`
3. Disconnection timestamp recorded
4. State saved to database
5. All players notified

### Player Reconnects
1. Opens site, sees "Rejoin Game?" dialog
2. Clicks "Rejoin"
3. Backend recognizes device ID
4. Full state restored: word, impostor status, clues, votes
5. Player list updated on all devices
6. Game continues

### Background Cleanup (runs every 5 seconds)
1. Check for disconnected player's turn > 30s → skip turn
2. Check for disconnected players > 30s → remove permanently
3. Check if host timed out → end game
4. Check if < 3 players → end game

## Database Schema

### games
- `code` (PK): 4-letter game code
- `host_name`: Name of host player
- `phase`: Current game phase (lobby/playing/clues/voting/reveal)
- `secret_word`: The secret word (or null)
- `impostor_name`: Who is the impostor
- `turn_order`: JSON array of player names
- `current_turn_index`: Whose turn it is
- `created_at`: Timestamp
- `updated_at`: Timestamp

### players
- `game_code`, `name` (PK): Composite key
- `device_id`: UUID for reconnection
- `ip_address`: Device IP
- `is_host`: Boolean
- `is_impostor`: Boolean
- `is_connected`: Boolean

### clues
- `id` (PK): Auto-increment
- `game_code`: Foreign key
- `player_name`: Who gave clue
- `text`: The clue
- `submitted_at`: Timestamp

### votes
- `game_code`, `voter_name` (PK): Composite key
- `target_name`: Who they voted for

## Testing Reconnection

### Test Scenario 1: Player Disconnect During Clue Phase
1. Start game with 4 players
2. Player 2 closes browser during clue round
3. Wait - their turn waits 30s, then auto-skips
4. Player 2 reopens site → sees "Rejoin" dialog
5. Clicks "Rejoin" → sees current game state, can continue

### Test Scenario 2: Host Disconnect
1. Host closes browser
2. Players see: "Host disconnected. They have 30s to rejoin..."
3. If host rejoins < 30s: Game continues
4. If host doesn't rejoin: Game ends after 30s

### Test Scenario 3: Multiple Disconnects
1. 5 players start game
2. 2 players disconnect
3. Wait 30s → they're removed
4. 3 players remain → game continues
5. 1 more disconnects → only 2 remain → game ends

## Files Modified

**Backend:**
- `backend/database.py` (NEW) - SQLite persistence layer
- `backend/models.py` - Added `device_id` field
- `backend/game.py` - Added DB saves, timeout tracking, cleanup functions
- `backend/main.py` - Added background cleanup task, reconnection logic

**Frontend:**
- `frontend/src/utils/device.js` (NEW) - Device ID and session management
- `frontend/src/stores/game.js` - Added reconnection handlers
- `frontend/src/composables/useWebSocket.js` - State restoration on reconnect
- `frontend/src/views/HomeView.vue` - Rejoin dialog and logic

## Configuration

### Timeout Settings
In `backend/game.py`:
```python
DISCONNECTION_TIMEOUT = 30  # seconds
```

### Cleanup Interval
In `backend/main.py`:
```python
await asyncio.sleep(5)  # Check every 5 seconds
```

## Database Location

- **File**: `backend/impostor_who.db` (SQLite)
- **Created automatically** on first run
- **Persists** across server restarts
- **Cleared manually** if needed (just delete the file)
