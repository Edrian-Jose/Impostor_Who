# Data Model: Core Playable Game (MVP) - Enhanced

**Feature**: 001-core-game-mvp
**Date**: 2026-02-06
**Updated**: 2026-02-06

## Overview

Game state is persisted to SQLite database (`impostor_who.db`) with in-memory cache for performance. Database enables reconnection, survives server restarts, and tracks disconnection timeouts. Frontend mirrors relevant state via WebSocket updates.

## Entities

### GameSession

The root entity representing an active game.

| Field | Type | Description |
|-------|------|-------------|
| `code` | `str` | 4-letter uppercase game code (e.g., "ABCD") |
| `host_name` | `str` | Name of the player who created the game |
| `players` | `list[Player]` | All players in the game (including host) |
| `phase` | `GamePhase` | Current game phase |
| `secret_word` | `str \| None` | The word non-impostors must describe |
| `impostor_name` | `str \| None` | Name of the impostor player |
| `helper_clue` | `str \| None` | **NEW**: Helper clue for first-turn impostor |
| `turn_order` | `list[str]` | Randomized player names for clue giving |
| `current_turn_index` | `int` | Index into turn_order (0-based) |
| `clues` | `list[Clue]` | All submitted clues |
| `votes` | `dict[str, str]` | voter_name → voted_for_name |
| `created_at` | `datetime` | When game was created |
| `updated_at` | `datetime` | **NEW**: Last database update timestamp |

**Lifecycle**:
```
LOBBY → PLAYING → CLUES → VOTING → REVEAL → (LOBBY on Play Again)
```

### Player

A participant in the game.

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Unique display name within the game |
| `ip_address` | `str` | Device IP for identification |
| `device_id` | `str` | **NEW**: UUID for reconnection (stored in localStorage) |
| `is_host` | `bool` | True if this player created the game |
| `is_impostor` | `bool` | True if assigned as impostor (set at game start) |
| `is_connected` | `bool` | True if WebSocket is active |

**Constraints**:
- Name must be unique within a game (FR-006)
- 3-8 players per game (FR-004)

### Clue

A hint given by a player during the clue round.

| Field | Type | Description |
|-------|------|-------------|
| `player_name` | `str` | Who gave the clue |
| `text` | `str` | The clue text (any length allowed) |
| `submitted_at` | `datetime` | When clue was submitted |

**Constraints**:
- Cannot be empty (FR-016, edge case)
- One clue per player per round

### Vote

A player's guess at who the impostor is.

| Field | Type | Description |
|-------|------|-------------|
| `voter_name` | `str` | Who cast the vote |
| `target_name` | `str` | Who they voted for |

**Constraints**:
- Cannot vote for self (FR-021)
- One vote per player

### GamePhase (Enum)

```python
class GamePhase(str, Enum):
    LOBBY = "lobby"       # Waiting for players, host can start
    PLAYING = "playing"   # Word/impostor revealed, waiting for clues to begin
    CLUES = "clues"       # Players giving clues in turn order
    VOTING = "voting"     # All players vote for suspected impostor
    REVEAL = "reveal"     # Results shown, can play again
```

### WordCategory

Hardcoded word lists with helper clues.

**Structure** (Python dict):
```python
{
  "word": {
    "category": "Food",
    "hints": ["hint1", "hint2", "hint3", "hint4", "hint5"]
  }
}
```

| Category | Words | Helper Clues (5 per word) |
|----------|-------|---------------------------|
| Food | pizza, burger, sushi, pasta, taco, salad, steak, soup, sandwich, noodles | e.g., "italian", "cheese", "round" for pizza |
| Animals | dog, cat, elephant, tiger, penguin, dolphin, eagle, snake, rabbit, bear | e.g., "pet", "furry", "loyal" for dog |

### DisconnectionTimer

**NEW**: Tracks when players disconnect for timeout enforcement.

| Field | Type | Description |
|-------|------|-------------|
| `game_code` | `str` | Which game |
| `player_name` | `str` | Which player |
| `disconnect_time` | `datetime` | When they disconnected |

**Constraints**:
- Timeout threshold: 30 seconds
- Checked every 5 seconds by background task

## State Transitions

```
┌─────────┐
│  LOBBY  │◄──────────────────────────────┐
└────┬────┘                               │
     │ host clicks "Start Game"           │
     │ (3-8 players required)             │
     ▼                                    │
┌─────────┐                               │
│ PLAYING │ assign impostor, show word    │
└────┬────┘                               │
     │ automatic after 3s delay           │
     ▼                                    │
┌─────────┐                               │
│  CLUES  │ players give clues in order   │
└────┬────┘                               │
     │ all players submitted              │
     ▼                                    │
┌─────────┐                               │
│ VOTING  │ everyone votes                │
└────┬────┘                               │
     │ all voted OR host force-ends       │
     ▼                                    │
┌─────────┐                               │
│ REVEAL  │ show results                  │
└────┬────┘                               │
     │ host clicks "Play Again"           │
     └────────────────────────────────────┘
```

## Backend State Structure

```python
# In-memory cache (game.py)
from models import GameSession

games: dict[str, GameSession] = {}  # game_code → GameSession (cache)

# WebSocket connections (main.py)
from fastapi import WebSocket

connections: dict[str, dict[str, WebSocket]] = {}  # game_code → {player_name → WebSocket}

# Disconnection tracking (game.py) - NEW
from datetime import datetime

disconnection_times: dict[str, dict[str, datetime]] = {}  # game_code → {player_name → disconnect_time}
```

## Database Schema (SQLite)

**File**: `backend/impostor_who.db`

###games` Table

| Column | Type | Description |
|--------|------|-------------|
| `code` | TEXT PRIMARY KEY | Game code |
| `host_name` | TEXT | Host player name |
| `phase` | TEXT | Current phase (lobby/playing/clues/voting/reveal) |
| `secret_word` | TEXT | Secret word (nullable) |
| `impostor_name` | TEXT | Impostor's name (nullable) |
| `helper_clue` | TEXT | **NEW**: Helper for first-turn impostor (nullable) |
| `turn_order` | TEXT | JSON array of player names |
| `current_turn_index` | INTEGER | Current turn (0-based) |
| `created_at` | TEXT | ISO timestamp |
| `updated_at` | TEXT | ISO timestamp |

### `players` Table

| Column | Type | Description |
|--------|------|-------------|
| `game_code` | TEXT | Foreign key |
| `name` | TEXT | Player name |
| `ip_address` | TEXT | Device IP |
| `device_id` | TEXT | **NEW**: UUID for reconnection |
| `is_host` | INTEGER (bool) | 1 if host |
| `is_impostor` | INTEGER (bool) | 1 if impostor |
| `is_connected` | INTEGER (bool) | 1 if connected |

PRIMARY KEY: (`game_code`, `name`)

### `clues` Table

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PRIMARY KEY | Auto-increment |
| `game_code` | TEXT | Foreign key |
| `player_name` | TEXT | Who gave clue |
| `text` | TEXT | Clue text |
| `submitted_at` | TEXT | ISO timestamp |

### `votes` Table

| Column | Type | Description |
|--------|------|-------------|
| `game_code` | TEXT | Foreign key |
| `voter_name` | TEXT | Who voted |
| `target_name` | TEXT | Who they voted for |

PRIMARY KEY: (`game_code`, `voter_name`)

## Frontend State Structure (Pinia)

```javascript
// stores/game.js
export const useGameStore = defineStore('game', {
  state: () => ({
    gameCode: null,        // Current game code
    playerName: null,      // This player's name
    isHost: false,         // Is this player the host?
    isConnected: false,    // WebSocket connection status

    // Synced from server
    players: [],           // All players in game
    phase: 'lobby',        // Current phase
    secretWord: null,      // Word (null if impostor)
    isImpostor: false,     // Am I the impostor?
    helperClue: null,      // NEW: Helper for first-turn impostor
    turnOrder: [],         // Order of clue giving
    currentTurnIndex: 0,   // Whose turn
    clues: [],             // All submitted clues
    votes: {},             // All votes (revealed at end)
    votesCast: 0,          // NEW: Vote progress tracking
    votesNeeded: 0,        // NEW: Total votes needed
    result: null,          // Game outcome
    error: null,           // NEW: Error messages
  })
})
```

## Validation Rules

| Rule | Entity | Enforcement |
|------|--------|-------------|
| Unique name per game | Player | Check on join, reject duplicates |
| Unique device per player | Player | **NEW**: Device ID must be unique per game |
| 3-8 players | GameSession | Block start if < 3, block join if > 8 |
| One impostor | GameSession | Random selection at start |
| Non-empty clue | Clue | Frontend disables button, backend validates |
| No duplicate clues | Clue | **NEW**: Backend validates against all previous clues |
| No word overlap | Clue | **NEW**: Cannot use words from previous clues |
| No secret word | Clue (non-impostor) | **NEW**: Cannot use secret word or its parts |
| No helper clue | Clue (impostor) | **NEW**: Cannot reuse helper clue or its parts |
| No self-vote | Vote | Frontend hides self, backend validates |
| Host-only actions | GameSession | Check player.is_host for start/force-end |
| 30s disconnect timeout | Player | **NEW**: Removed if disconnected > 30s |
| Minimum players | GameSession | **NEW**: Game ends if < 3 connected players |
