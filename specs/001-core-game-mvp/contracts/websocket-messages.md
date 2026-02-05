# WebSocket Message Contracts

**Feature**: 001-core-game-mvp
**Date**: 2026-02-06

## Connection

**Endpoint**: `ws://{host_ip}:8000/ws/{game_code}/{player_name}`

**Connection Flow**:
1. Client connects with game code and player name in URL
2. Server validates game exists and name is available
3. On success: connection established, server sends `connected` message
4. On failure: connection closed with error code

**Disconnection**:
- Server removes player from active connections
- Broadcasts `player_left` to remaining players
- If host disconnects, broadcasts `game_ended`

## Message Format

All messages are JSON with this structure:

```json
{
  "type": "message_type",
  "payload": { ... }
}
```

---

## Server → Client Messages

### `connected`

Sent immediately after successful WebSocket connection.

```json
{
  "type": "connected",
  "payload": {
    "game_code": "ABCD",
    "player_name": "Alice",
    "is_host": true,
    "players": [
      { "name": "Alice", "is_host": true, "is_connected": true }
    ],
    "phase": "lobby"
  }
}
```

### `player_joined`

Broadcast when a new player joins the lobby.

```json
{
  "type": "player_joined",
  "payload": {
    "player": {
      "name": "Bob",
      "is_host": false,
      "is_connected": true
    },
    "player_count": 2
  }
}
```

### `player_left`

Broadcast when a player disconnects.

```json
{
  "type": "player_left",
  "payload": {
    "player_name": "Bob",
    "player_count": 1
  }
}
```

### `game_started`

Broadcast when host starts the game. Each player receives personalized version.

```json
{
  "type": "game_started",
  "payload": {
    "phase": "playing",
    "secret_word": "pizza",      // null if player is impostor
    "is_impostor": false,        // true if player is impostor
    "turn_order": ["Alice", "Bob", "Charlie"],
    "current_turn_index": 0
  }
}
```

### `clues_phase_started`

Broadcast after brief delay to transition from word reveal to clue giving.

```json
{
  "type": "clues_phase_started",
  "payload": {
    "phase": "clues",
    "current_turn_index": 0,
    "current_player": "Alice"
  }
}
```

### `clue_submitted`

Broadcast when a player submits their clue.

```json
{
  "type": "clue_submitted",
  "payload": {
    "player_name": "Alice",
    "clue": "cheesy",
    "current_turn_index": 1,
    "current_player": "Bob"   // null if all clues done
  }
}
```

### `voting_started`

Broadcast when all clues are submitted.

```json
{
  "type": "voting_started",
  "payload": {
    "phase": "voting",
    "clues": [
      { "player_name": "Alice", "text": "cheesy" },
      { "player_name": "Bob", "text": "round" },
      { "player_name": "Charlie", "text": "italian" }
    ],
    "voting_timeout_seconds": 60
  }
}
```

### `vote_received`

Broadcast when a vote is cast (does not reveal who voted for whom).

```json
{
  "type": "vote_received",
  "payload": {
    "votes_cast": 2,
    "votes_needed": 3
  }
}
```

### `game_revealed`

Broadcast when voting ends (all voted or host force-ended).

```json
{
  "type": "game_revealed",
  "payload": {
    "phase": "reveal",
    "secret_word": "pizza",
    "impostor_name": "Bob",
    "impostor_caught": true,      // true if impostor got most votes
    "vote_results": {
      "Alice": 0,
      "Bob": 2,
      "Charlie": 1
    },
    "winner": "players"           // "players" or "impostor"
  }
}
```

### `game_reset`

Broadcast when host clicks "Play Again".

```json
{
  "type": "game_reset",
  "payload": {
    "phase": "lobby",
    "players": [
      { "name": "Alice", "is_host": true, "is_connected": true },
      { "name": "Bob", "is_host": false, "is_connected": true },
      { "name": "Charlie", "is_host": false, "is_connected": true }
    ]
  }
}
```

### `game_ended`

Broadcast when host disconnects mid-game.

```json
{
  "type": "game_ended",
  "payload": {
    "reason": "host_disconnected"
  }
}
```

### `error`

Sent to a single client when their action fails.

```json
{
  "type": "error",
  "payload": {
    "code": "INVALID_ACTION",
    "message": "It's not your turn to give a clue"
  }
}
```

**Error Codes**:
- `NOT_YOUR_TURN` - Tried to submit clue when not their turn
- `INVALID_VOTE` - Tried to vote for self or invalid player
- `NOT_HOST` - Non-host tried host-only action
- `GAME_NOT_FOUND` - Game code doesn't exist
- `NAME_TAKEN` - Player name already in use
- `GAME_FULL` - Game has 8 players already

---

## Client → Server Messages

### `start_game`

Host starts the game (requires 3-8 players).

```json
{
  "type": "start_game",
  "payload": {}
}
```

### `submit_clue`

Player submits their clue (only valid on their turn).

```json
{
  "type": "submit_clue",
  "payload": {
    "clue": "cheesy"
  }
}
```

### `cast_vote`

Player votes for suspected impostor.

```json
{
  "type": "cast_vote",
  "payload": {
    "target_name": "Bob"
  }
}
```

### `end_voting`

Host force-ends voting before timeout.

```json
{
  "type": "end_voting",
  "payload": {}
}
```

### `play_again`

Host resets game to lobby.

```json
{
  "type": "play_again",
  "payload": {}
}
```

---

## HTTP Endpoints

In addition to WebSocket, two HTTP endpoints are needed for initial setup:

### `POST /api/games`

Create a new game.

**Request**:
```json
{
  "host_name": "Alice"
}
```

**Response** (201 Created):
```json
{
  "game_code": "ABCD",
  "host_name": "Alice",
  "join_url": "http://192.168.1.100:8000/join/ABCD"
}
```

### `GET /api/games/{code}`

Check if game exists (for join validation).

**Response** (200 OK):
```json
{
  "game_code": "ABCD",
  "player_count": 3,
  "phase": "lobby",
  "can_join": true
}
```

**Response** (404 Not Found):
```json
{
  "error": "Game not found"
}
```

**Response** (200 OK, but full):
```json
{
  "game_code": "ABCD",
  "player_count": 8,
  "phase": "lobby",
  "can_join": false,
  "reason": "Game is full"
}
```
