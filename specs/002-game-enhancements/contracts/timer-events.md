# Timer Events

WebSocket events for clue timer and vote timer management.

---

## Server → Client

### `timer_start`

Server starts a countdown timer for the current player's turn.

**Trigger**: When player's turn begins and `game.settings.clueTimer != "Off"`

**Payload**:
```json
{
  "type": "timer_start",
  "duration": 15,
  "currentPlayerId": "player_123",
  "currentPlayerName": "Alice"
}
```

**Fields**:
| Field | Type | Description |
|-------|------|-------------|
| `duration` | `number` | Timer duration in seconds (10, 15, or 30) |
| `currentPlayerId` | `string` | Player whose turn is being timed |
| `currentPlayerName` | `string` | Player's display name (for UI) |

**Frontend Action**:
- Start local countdown timer from `duration` seconds
- Display timer visually for all players (FR-011)
- Current player sees timer on their clue input screen
- Other players see timer as spectators

**Success Criteria**: SC-002 - Timer visible and synchronized within 500ms

---

### `timer_tick`

Server sends countdown tick every 1 second.

**Trigger**: Server-authoritative timer loop (every 1 second until timer expires)

**Payload**:
```json
{
  "type": "timer_tick",
  "remaining": 12
}
```

**Fields**:
| Field | Type | Description |
|-------|------|-------------|
| `remaining` | `number` | Seconds remaining (0 to duration) |

**Frontend Action**:
- Sync client-side timer to `remaining` value (correct any drift)
- If `remaining == 5`, trigger warning:
  - Play audio beep (Web Audio API) - FR-012
  - Trigger device vibration (Vibration API) - FR-012
  - Visual indicator (timer turns red, pulsing animation)

**Success Criteria**: SC-002 - Sync within 500ms accuracy (1s ticks ensure max 500ms drift)

---

### `timer_expired`

Server notifies all clients that timer reached 0 and player was auto-skipped.

**Trigger**: When `remaining == 0` and player has not submitted clue

**Payload**:
```json
{
  "type": "timer_expired",
  "playerId": "player_123",
  "playerName": "Alice",
  "nextPlayerId": "player_456",
  "nextPlayerName": "Bob"
}
```

**Fields**:
| Field | Type | Description |
|-------|------|-------------|
| `playerId` | `string` | Player who was auto-skipped |
| `playerName` | `string` | Skipped player's display name |
| `nextPlayerId` | `string` | Next player's turn (or null if round ended) |
| `nextPlayerName` | `string` | Next player's display name (or null) |

**Frontend Action**:
- Stop client-side timer
- Display "..." as skipped player's clue (FR-013)
- Show notification: "Alice's turn was skipped (time expired)"
- Proceed to next player's turn (if `nextPlayerId` is not null)

**Backend Behavior**:
- Server automatically submits "..." as player's clue
- Clue validation still applies (but "..." is always valid)
- Game state advances to next player or next phase

**Success Criteria**: SC-003 - Auto-skip within 1 second of expiration, all players see "..." immediately

---

### `timer_stopped`

Server notifies all clients that timer was stopped (player submitted clue early).

**Trigger**: When player submits clue before timer expires

**Payload**:
```json
{
  "type": "timer_stopped",
  "playerId": "player_123",
  "clue": "furry and playful"
}
```

**Fields**:
| Field | Type | Description |
|-------|------|-------------|
| `playerId` | `string` | Player who submitted clue |
| `clue` | `string` | The submitted clue text |

**Frontend Action**:
- Stop client-side timer immediately (FR-014)
- Display submitted clue
- Proceed to next player's turn

---

## Client → Server

### `submit_clue` (Extended from MVP)

Player submits clue during their turn (timer stops if active).

**Payload**:
```json
{
  "type": "submit_clue",
  "clue": "furry and playful"
}
```

**Backend Behavior** (extended for timer support):
```python
def handle_submit_clue(player_id: str, clue: str):
    # Validate clue (MVP logic)
    if not validate_clue(clue):
        return {"type": "error", "message": "Invalid clue"}

    # Stop timer if active (NEW)
    if game.clue_timer and game.clue_timer.current_player_id == player_id:
        game.clue_timer = None  # Destroy timer

    # Record clue
    game.add_clue(player_id, clue, game.current_round)

    # Broadcast timer stopped (NEW)
    broadcast({
        "type": "timer_stopped",
        "playerId": player_id,
        "clue": clue
    })

    # Continue to next player (MVP logic)
    next_player = game.advance_turn()
    if next_player:
        start_next_turn(next_player)
```

---

## Timer Synchronization Flow

**Example**: 15-second timer with 5-second warning

```
T=0s:
Server → All Clients:
{
  "type": "timer_start",
  "duration": 15,
  "currentPlayerId": "alice_123",
  "currentPlayerName": "Alice"
}

Frontend:
- Display timer at 15 seconds
- Start local countdown (setInterval 1s)

T=1s:
Server → All Clients:
{ "type": "timer_tick", "remaining": 14 }

Frontend:
- Sync local timer to 14 (correct any drift)

T=2s - T=9s:
Server sends tick every second, frontend syncs

T=10s:
Server → All Clients:
{ "type": "timer_tick", "remaining": 5 }

Frontend:
- Sync to 5 seconds
- Play beep sound (Web Audio API)
- Vibrate device (navigator.vibrate(200))
- Timer turns red and pulses

T=11s - T=14s:
Server sends ticks, timer continues countdown with warning style

T=15s:
Server → All Clients:
{
  "type": "timer_expired",
  "playerId": "alice_123",
  "playerName": "Alice",
  "nextPlayerId": "bob_456",
  "nextPlayerName": "Bob"
}

Frontend:
- Stop timer
- Display "Alice: ..." in clue list
- Show notification: "Alice's turn was skipped"
- Prepare for Bob's turn

Server → All Clients (next turn):
{
  "type": "timer_start",
  "duration": 15,
  "currentPlayerId": "bob_456",
  "currentPlayerName": "Bob"
}

Frontend:
- Start timer for Bob's turn
```

---

## Early Submission Flow

**Example**: Player submits clue at T=8s (7 seconds remaining)

```
T=0s - T=7s: Timer ticks normally

T=8s:
Client → Server:
{
  "type": "submit_clue",
  "clue": "furry and playful"
}

Server validates clue, stops timer

Server → All Clients:
{
  "type": "timer_stopped",
  "playerId": "alice_123",
  "clue": "furry and playful"
}

Frontend:
- Stop local timer immediately
- Display clue: "Alice: furry and playful"
- Proceed to next turn

(Server no longer sends timer_tick events for this turn)
```

---

## Frontend Timer Implementation

```javascript
// composables/useClueTimer.js
export function useClueTimer() {
  const remaining = ref(0)
  const isActive = ref(false)
  const hasWarned = ref(false)
  let localInterval = null

  const { playBeep, vibrate } = useTimerWarning()

  function startTimer(duration) {
    remaining.value = duration
    isActive.value = true
    hasWarned.value = false

    // Local countdown for smooth display
    localInterval = setInterval(() => {
      if (remaining.value > 0) {
        remaining.value -= 1

        // Warning at 5 seconds
        if (remaining.value === 5 && !hasWarned.value) {
          playBeep()
          vibrate()
          hasWarned.value = true
        }
      }
    }, 1000)
  }

  function syncTimer(serverRemaining) {
    // Sync with server tick (correct any drift)
    if (Math.abs(remaining.value - serverRemaining) > 1) {
      // Drift > 1 second, hard reset
      remaining.value = serverRemaining
    }

    if (serverRemaining === 0) {
      stopTimer()
    }
  }

  function stopTimer() {
    if (localInterval) {
      clearInterval(localInterval)
      localInterval = null
    }
    isActive.value = false
    remaining.value = 0
  }

  return {
    remaining,
    isActive,
    hasWarned,
    startTimer,
    syncTimer,
    stopTimer
  }
}
```

---

## Edge Cases

**Player disconnects during timer**:
- Timer continues on server
- If player doesn't reconnect before expiration, turn is auto-skipped
- Reconnected player sees current timer state via `game_state` sync

**Timer expires while player is typing**:
- Client receives `timer_expired` event
- Input field cleared, turn skipped
- "..." clue recorded automatically
- Edge Case from spec: "If player is typing when timer expires, input is cleared"

**Server lag causes late tick delivery**:
- Client receives `timer_tick` with `remaining: 3` when local timer shows 5
- Client immediately syncs to server value (3 seconds)
- Max drift: 500ms (within SC-002 success criteria)

**Vote timer (not implemented in MVP, placeholder for future)**:
- Similar structure to clue timer
- Applied during voting phase
- Auto-ends voting when time expires (votes cast so far are counted)
