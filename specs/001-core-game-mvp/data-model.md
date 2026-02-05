# Data Model: Core Playable Game (MVP)

**Feature**: 001-core-game-mvp
**Date**: 2026-02-06

## Overview

All game state is held in-memory on the backend. No database. The frontend mirrors relevant state via WebSocket updates.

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
| `turn_order` | `list[str]` | Randomized player names for clue giving |
| `current_turn_index` | `int` | Index into turn_order (0-based) |
| `clues` | `list[Clue]` | All submitted clues |
| `votes` | `dict[str, str]` | voter_name → voted_for_name |
| `created_at` | `datetime` | When game was created |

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

Hardcoded word lists.

| Category | Words |
|----------|-------|
| Food | pizza, burger, sushi, pasta, taco, salad, steak, soup, sandwich, noodles |
| Animals | dog, cat, elephant, tiger, penguin, dolphin, eagle, snake, rabbit, bear |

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
# In-memory storage (game.py)
from models import GameSession

games: dict[str, GameSession] = {}  # game_code → GameSession

# WebSocket connections (main.py)
from fastapi import WebSocket

connections: dict[str, dict[str, WebSocket]] = {}  # game_code → {player_name → WebSocket}
```

## Frontend State Structure (Pinia)

```javascript
// stores/game.js
export const useGameStore = defineStore('game', {
  state: () => ({
    gameCode: null,        // Current game code
    playerName: null,      // This player's name
    isHost: false,         // Is this player the host?

    // Synced from server
    players: [],           // All players in game
    phase: 'lobby',        // Current phase
    secretWord: null,      // Word (null if impostor)
    isImpostor: false,     // Am I the impostor?
    turnOrder: [],         // Order of clue giving
    currentTurnIndex: 0,   // Whose turn
    clues: [],             // All submitted clues
    votes: {},             // All votes (revealed at end)
    result: null,          // Game outcome
  })
})
```

## Validation Rules

| Rule | Entity | Enforcement |
|------|--------|-------------|
| Unique name per game | Player | Check on join, reject duplicates |
| 3-8 players | GameSession | Block start if < 3, block join if > 8 |
| One impostor | GameSession | Random selection at start |
| Non-empty clue | Clue | Frontend disables button, backend validates |
| No self-vote | Vote | Frontend hides self, backend validates |
| Host-only actions | GameSession | Check player.is_host for start/force-end |
