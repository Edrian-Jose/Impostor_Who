# Feature Changes After Initial Implementation

**Date**: 2026-02-06
**Branch**: 001-core-game-mvp
**Status**: Implemented

This document captures all feature requests and changes made after the initial `/speckit.implement` execution.

---

## 1. Device-Based Reconnection System

### Request
"Handle cases where one device got disconnected, they must be able to rejoin. Maybe put a unique identifier to a device that is saved in db so that when they got connected again in the site, they will continue the game"

### Implementation

**Backend**:
- Added `device_id` field to Player model (UUID stored in browser localStorage)
- SQLite database persistence for all game state
- `database.py` module with full CRUD operations
- Games persist across server restarts

**Frontend**:
- `frontend/src/utils/device.js` - Device ID generation and session storage
- Reconnection dialog on app load if previous session detected
- Full game state restoration on reconnect (word, impostor status, clues, votes)

**Database Schema**:
- `games` table: code, host_name, phase, secret_word, impostor_name, helper_clue, turn_order, current_turn_index
- `players` table: game_code, name, device_id, ip_address, is_host, is_impostor, is_connected
- `clues` table: game_code, player_name, text, submitted_at
- `votes` table: game_code, voter_name, target_name

**Files Created**:
- `backend/database.py` (205 lines)
- `frontend/src/utils/device.js` (67 lines)

---

## 2. Disconnection Handling & Cleanup

### Request
"When a user got disconnected, he/she was removed in the list of players of host, and if he/she then rejoin the game, he/she was not re-added in the list of players in the host, but in other devices (not the host) it was updated."

"Also when the player got disconnected, The other players already see that the player was disconnected but the game is still waiting saying 'Waiting for [player] to give a clue...' It must be handled, when a player that is disconnected didn't return for 30 seconds, it must be permanently removed, if the remaining players then are only 2 then the game ended."

"Also handle when the host got disconnected. The game data should always be saved to database, everytime there's a happening like when a player disconnected, etc. so that the host can rejoin if he/she disconnected"

### Implementation

**30-Second Timeout System**:
- Background cleanup task runs every 5 seconds
- Tracks disconnection timestamps for each player
- After 30 seconds:
  - Non-host players: Permanently removed
  - Host: Game ends for everyone
  - Turn auto-skipped if it's their turn
  - Game ends if < 3 connected players remain

**Player Disconnection**:
- Players marked as `is_connected: false` (not removed from list)
- Shown as grayed out in player list
- Disconnection timestamp recorded
- Game state saved to database

**Player Reconnection**:
- Device ID checked against existing players
- If found: `is_connected: true`, timer cleared
- Full state restored: word, impostor status, clues, votes, results
- All players notified with `player_reconnected` message
- Works at any game phase

**Host Reconnection**:
- Host gets 30 seconds to rejoin (same as other players)
- Players see warning: "Host disconnected. They have 30 seconds..."
- If host rejoins: Game continues
- If host times out: Game ends for everyone

**Auto-Skip Disconnected Turns**:
- If it's a disconnected player's turn for > 30s
- Turn automatically skipped with "(disconnected)" clue
- Next player's turn begins
- Voting phase starts if all clues submitted

**Game End Conditions**:
- Host disconnected > 30s
- < 3 connected players after removals
- All players notified with appropriate message

**Files Modified**:
- `backend/game.py` - Added timeout tracking, cleanup functions
- `backend/main.py` - Added background cleanup task, enhanced disconnect handling
- `frontend/src/stores/game.js` - Changed `removePlayer()` to mark disconnected instead of remove
- `frontend/src/composables/useWebSocket.js` - Handle `player_reconnected` and `player_removed` messages

---

## 3. First-Turn Impostor Helper Clues

### Request
"Isn't it a bit too hard for impostor if he/she was the first turn? Maybe if the impostor is the first turn, we can give a clue to him for that word (it is not the guessing word, but was related to it). only the impostor can see it, and only on that turn. This was so that he/she can give a clue using that already existing clue without revealing the guessing word to him/her.

So for our every predefined words, there must be a set of predefined related words to it, which we will use whenever the impostor is the first turn. its our help to him/her"

### Implementation

**Helper Clue System**:
- Each word has 5 predefined helper clues
- Helper clue generated if `turn_order[0] == impostor_name`
- Shown ONLY to impostor, ONLY on their turn
- Cleared after first turn

**Word Structure**:
```python
WORDS_WITH_HINTS = {
    "pizza": {
        "category": "Food",
        "hints": ["italian", "cheese", "round", "food", "restaurant"]
    },
    # ... 20 words total with 5 hints each
}
```

**Backend**:
- Added `helper_clue` field to GameSession model
- `get_helper_clue(word)` function in `words.py`
- Helper clue sent in `game_started` message if impostor is first
- Helper clue included in reconnection state

**Frontend**:
- Added `helperClue` to game store
- Orange alert box showing helper clue when it's impostor's turn
- Reminder text: "Use this to help you give a believable clue!"
- Hidden after first clue submitted

**Examples**:
- Secret word: "pizza" → Helper: "italian", "cheese", "round", "food", or "restaurant"
- Secret word: "dog" → Helper: "pet", "furry", "mammal", "loyal", or "animal"

**Files Modified**:
- `backend/words.py` - Changed to dictionary structure with hints
- `backend/models.py` - Added `helper_clue` field
- `backend/game.py` - Helper clue generation in `start_game()`
- `backend/database.py` - Added `helper_clue` column
- `backend/main.py` - Send helper in `game_started` message
- `frontend/src/stores/game.js` - Added `helperClue` state
- `frontend/src/views/GameView.vue` - Display helper clue alert

---

## 4. Clue Uniqueness Validation

### Request
"A player cannot repeat the same clues that are sent by other players, even if the word he/she wanted to submit was only part of the clue of another player (e.g. moonlight is the already submitted clue, moon and light should already be prohibited). This rule must also be implemented when impostor was the first turn, remember we are giving him/her a helper clue, the clue that he/she will send must not be the helper clue nor a part of the helper clue"

### Implementation

**Validation Rules**:
1. **Exact duplicate**: Cannot reuse same clue
2. **Word overlap**: Cannot use words from previous clues
3. **Substring matching**: Cannot use parts of previous clue words
4. **Helper clue forbidden**: Impostor cannot use their helper clue or its parts

**Backend Function** (`is_clue_duplicate_or_partial`):
- Splits clues into words
- Checks exact matches
- Checks word-level overlaps in both directions
- Checks substring overlaps (e.g., "moon" in "moonlight")
- Validates against forbidden words (helper clue)

**Examples**:
- ✅ "cheesy" → ❌ "cheesy", "cheese", "cheeseburger"
- ✅ "moonlight" → ❌ "moon", "light", "moonlight", "moonbeam"
- ✅ "fast food" → ❌ "fast", "food", "food truck"
- Helper: "italian" → ❌ "italian", "italy"

**Error Messages**:
- "This clue was already used by another player"
- "'word' was already part of another clue"
- "'word' overlaps with previous clue 'other'"
- "You cannot use the helper clue itself"
- "'word' is part of your helper clue"

**Frontend**:
- Inline error alert in `ClueInput.vue`
- Clue text preserved on error (can edit, not retype)
- Hint: "Don't use the secret word or repeat previous clues"
- Auto-clears on dismiss

**Files Modified**:
- `backend/game.py` - Added `is_clue_duplicate_or_partial()` function
- `frontend/src/components/ClueInput.vue` - Error display and validation feedback

---

## 5. Secret Word Protection (Non-Impostors)

### Request
"Players who are not impostors cannot submit the guessing word as a clue, the impostor can, so if it was sent as a clue it will now obvious who is the impostor."

### Implementation

**Validation for Non-Impostors**:
- Cannot use the secret word exactly
- Cannot use words containing the secret word
- Cannot use words that are contained in the secret word

**Validation for Impostor**:
- CAN use the secret word (high-risk strategy, obvious tell)

**Examples** (Secret word: "pizza"):
- Non-impostor:
  - ❌ "pizza"
  - ❌ "pizzas"
  - ❌ "pizzeria"
  - ✅ "italian", "cheese", "round"
- Impostor:
  - ✅ "pizza" (allowed, but makes them obvious!)

**Error Messages**:
- "You cannot use the secret word in your clue!"
- "Your clue contains part of the secret word!"

**Files Modified**:
- `backend/game.py` - Added secret word validation in `submit_clue()`

---

## Supporting Infrastructure

### PowerShell Management Scripts

**Created**: `start-servers.ps1`, `stop-servers.ps1`

**Purpose**: Easy server management

**Features**:
- `start-servers.ps1`: Starts both backend and frontend in separate windows
- `stop-servers.ps1`: Kills processes on ports 8080 and 5173
- Auto-detects local IP and displays share URL
- Checks dependencies before starting

**Files Created**:
- `start-servers.ps1` (63 lines)
- `stop-servers.ps1` (31 lines)

### Documentation

**Created**: `RECONNECTION.md`, `GAME_RULES.md`

**Files Created**:
- `RECONNECTION.md` - Technical docs for reconnection system
- `GAME_RULES.md` - Player-facing game rules

---

## Summary of Changes

### Features Added
1. ✅ Device-based reconnection with UUID
2. ✅ SQLite database persistence
3. ✅ 30-second disconnection timeout
4. ✅ Auto-skip disconnected player turns
5. ✅ Auto-remove timed-out players
6. ✅ Host reconnection support
7. ✅ Helper clues for first-turn impostors
8. ✅ Duplicate clue prevention (word-level)
9. ✅ Secret word protection (non-impostors)
10. ✅ PowerShell server management scripts

### Files Created (8)
- `backend/database.py`
- `frontend/src/utils/device.js`
- `start-servers.ps1`
- `stop-servers.ps1`
- `RECONNECTION.md`
- `GAME_RULES.md`
- `specs/specs-changed.md` (this file)

### Files Modified (12)
- `backend/models.py` - device_id, helper_clue fields
- `backend/game.py` - reconnection, timeouts, validation, helper clues
- `backend/main.py` - background cleanup, reconnection handling
- `backend/words.py` - helper clue structure
- `frontend/src/stores/game.js` - reconnection state, helper clue
- `frontend/src/composables/useWebSocket.js` - reconnection messages
- `frontend/src/views/HomeView.vue` - rejoin dialog
- `frontend/src/views/GameView.vue` - helper clue display
- `frontend/src/components/ClueInput.vue` - validation errors
- `frontend/vite.config.js` - port 8080
- `.gitignore` - Python/Node patterns
- `specs/001-core-game-mvp/quickstart.md` - Updated with scripts

### Database Schema
- 4 tables: games, players, clues, votes
- Real-time persistence on all state changes
- Supports reconnection and server restart

### Configuration Values
- Disconnection timeout: 30 seconds
- Cleanup check interval: 5 seconds
- Backend port: 8080 (changed from 8000)
- Frontend port: 5173

---

## Technical Architecture Improvements

### Before (MVP)
- In-memory game state only
- No reconnection support
- Disconnected players removed immediately
- Host disconnect = instant game end
- No helper clues
- No clue validation

### After (Production-Ready)
- SQLite database persistence
- Device-based reconnection at any phase
- 30-second grace period for disconnections
- Background cleanup with smart timeouts
- Host can reconnect within 30s
- Helper clues for game balance
- Comprehensive clue validation (duplicates, secret word, helper clue)
- Auto-skip blocked turns
- Auto-end when insufficient players

---

## Validation Rules Summary

### Clue Submission Rules

**For All Players**:
1. ❌ Cannot repeat exact clues
2. ❌ Cannot use words from previous clues
3. ❌ Cannot use substrings of previous clues
4. ✅ Can use multi-word clues
5. ❌ Cannot submit empty clues

**For Non-Impostors**:
6. ❌ Cannot use the secret word
7. ❌ Cannot use words containing/contained by secret word

**For Impostors with Helper Clue**:
8. ❌ Cannot use the helper clue itself
9. ❌ Cannot use words overlapping with helper clue
10. ✅ CAN use the secret word (risky strategy)

---

## User Experience Improvements

### Reconnection Flow
1. Disconnect (close browser, network issue, etc.)
2. Reopen site → See "Rejoin Game?" dialog
3. Click "Rejoin" → Full state restored
4. Auto-navigate to current phase (lobby/game)
5. Continue playing seamlessly

### Disconnection Visibility
- Disconnected players grayed out (not removed)
- Host sees warning if host disconnects
- 30-second countdown implicit
- Auto-removal with notification after timeout

### First-Turn Impostor
- Helper clue shown in orange alert box
- Only visible when it's their turn
- Clear instructions: "Use this to help you give a believable clue!"
- Removed after turn ends

### Clue Validation Feedback
- Inline error alerts below input
- Specific error messages (which word conflicted)
- Clue text preserved for editing
- Hint always visible: "Don't use the secret word or repeat previous clues"

---

## Testing Scenarios

### Scenario 1: Basic Reconnection
1. Join game as player
2. Close browser mid-game
3. Reopen → Click "Rejoin"
4. See full game state restored

### Scenario 2: Turn Timeout
1. 4 players, Player 2's turn
2. Player 2 disconnects
3. Wait 30 seconds
4. Turn auto-skipped with "(disconnected)" clue
5. Next player's turn begins

### Scenario 3: Host Reconnection
1. Host disconnects
2. Players see warning message
3. Host rejoins within 30s
4. Game continues normally

### Scenario 4: Helper Clue
1. Start game, impostor is first in turn order
2. Impostor sees helper clue (e.g., "italian" for "pizza")
3. Impostor gives clue using context
4. Helper clue hidden after their turn

### Scenario 5: Clue Validation
1. Player 1: "moonlight"
2. Player 2 tries: "moon" → ❌ Error
3. Player 2 tries: "bright" → ✅ Accepted

### Scenario 6: Secret Word Protection
1. Secret word: "pizza"
2. Non-impostor tries: "pizza" → ❌ Error
3. Impostor tries: "pizza" → ✅ Accepted (obvious impostor!)

---

## Performance Considerations

- Database operations: Async, non-blocking
- Cleanup task: Every 5 seconds (low overhead)
- WebSocket messages: Minimal payload size
- localStorage: Only device ID and last session (< 1 KB)

---

## Future Considerations (Not Implemented)

These were considered but deferred:
- Customizable disconnection timeout (hardcoded to 30s)
- Vote timestamp tracking for complex tie-breaking
- Player name length validation (no limit currently)
- Multiple simultaneous games per server (works, but not optimized)
- Server restart recovery (database exists, but WebSocket connections lost)
