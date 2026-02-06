# Lobby Events

WebSocket events for lobby UI enhancements (ready status, kick player, avatars).

---

## Client → Server

### `toggle_ready`

Player toggles their ready status in the lobby.

**Timing**: Only allowed when `game.state == "lobby"`

**Payload**:
```json
{
  "type": "toggle_ready"
}
```

**Backend Processing**:
```python
def handle_toggle_ready(player_id: str):
    player = game.players[player_id]
    player.ready_status = not player.ready_status

    broadcast({
        "type": "ready_status_changed",
        "playerId": player_id,
        "playerName": player.name,
        "ready": player.ready_status
    })
```

**Success Response**: Server broadcasts `ready_status_changed` to all players

---

### `kick_player`

Host kicks a non-host player from the lobby.

**Authorization**: Host only

**Timing**: Only allowed when `game.state == "lobby"` (Edge Case: host can only kick in lobby)

**Payload**:
```json
{
  "type": "kick_player",
  "playerId": "bob_456"
}
```

**Field Validation**:
| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `playerId` | `string` | Yes | Must be valid player_id, cannot be host |

**Backend Processing**:
```python
def handle_kick_player(requester_id: str, target_player_id: str):
    # Validate: requester is host
    if requester_id != game.host_id:
        return {"type": "error", "message": "Only host can kick players", "code": "UNAUTHORIZED"}

    # Validate: cannot kick host
    if target_player_id == game.host_id:
        return {"type": "error", "message": "Cannot kick the host", "code": "INVALID_TARGET"}

    # Validate: target player exists
    if target_player_id not in game.players:
        return {"type": "error", "message": "Player not found", "code": "PLAYER_NOT_FOUND"}

    # Remove player from game
    target_player = game.players[target_player_id]
    del game.players[target_player_id]

    # Notify kicked player
    send_to_player(target_player_id, {
        "type": "player_kicked",
        "message": "You were removed from the game"
    })

    # Broadcast to remaining players
    broadcast({
        "type": "player_left",
        "playerId": target_player_id,
        "playerName": target_player.name,
        "reason": "kicked"
    })
```

**Success Response**: Kicked player receives `player_kicked`, others receive `player_left`

**Error Responses**:
```json
// Non-host tried to kick
{
  "type": "error",
  "message": "Only host can kick players",
  "code": "UNAUTHORIZED"
}

// Tried to kick host
{
  "type": "error",
  "message": "Cannot kick the host",
  "code": "INVALID_TARGET"
}

// Player not found
{
  "type": "error",
  "message": "Player not found",
  "code": "PLAYER_NOT_FOUND"
}
```

---

## Server → Client

### `ready_status_changed`

Broadcast when any player toggles ready status.

**Trigger**: After player sends `toggle_ready`

**Payload**:
```json
{
  "type": "ready_status_changed",
  "playerId": "bob_456",
  "playerName": "Bob",
  "ready": true
}
```

**Fields**:
| Field | Type | Description |
|-------|------|-------------|
| `playerId` | `string` | Player who toggled ready |
| `playerName` | `string` | Player's display name |
| `ready` | `boolean` | New ready status (true = ready, false = not ready) |

**Frontend Action**:
- Update player's ready indicator in lobby (FR-042)
- Display checkmark or "Ready" badge next to player's avatar
- Optionally show notification: "Bob is ready!"

---

### `player_kicked`

Sent to the kicked player only.

**Trigger**: After host successfully kicks a player

**Payload**:
```json
{
  "type": "player_kicked",
  "message": "You were removed from the game"
}
```

**Frontend Action** (kicked player only):
- Show modal/toast: "You were removed from the game" (FR-045)
- Disconnect WebSocket
- Navigate to home screen

**Success Criteria**: SC-011 - Player removed within 2 seconds

---

### `player_joined` (Extended from MVP)

Broadcast when a new player joins the lobby.

**Extended Fields** (new in this feature):
```json
{
  "type": "player_joined",
  "playerId": "bob_456",
  "playerName": "Bob",
  "avatarColor": "#4ECDC4",
  "readyStatus": false,
  "totalScore": 0
}
```

**New Fields**:
| Field | Type | Description |
|-------|------|-------------|
| `avatarColor` | `string` | Assigned avatar background color (NEW) |
| `readyStatus` | `boolean` | Initial ready status (always false) (NEW) |
| `totalScore` | `number` | Initial score (0 for new players) (NEW) |

**Frontend Action**:
- Display player avatar with initials and color (FR-039, FR-040)
- Initialize ready status indicator (FR-042)
- Add player to leaderboard if scoring enabled (FR-036: starts at 0 points)

---

### `player_left` (Extended from MVP)

Broadcast when a player leaves or is kicked.

**Extended Fields**:
```json
{
  "type": "player_left",
  "playerId": "bob_456",
  "playerName": "Bob",
  "reason": "kicked"
}
```

**New Fields**:
| Field | Type | Description |
|-------|------|-------------|
| `reason` | `string` | "disconnected", "kicked", or "left" (NEW) |

**Frontend Action**:
- Remove player from lobby UI
- If `reason == "kicked"`, show notification: "Bob was kicked from the lobby"
- If `reason == "disconnected"`, show notification: "Bob disconnected"

---

## Example Ready Status Flow

```
1. Bob clicks "Ready" button in lobby

Client → Server:
{
  "type": "toggle_ready"
}

Server updates Bob's ready_status: false → true

Server → All Clients:
{
  "type": "ready_status_changed",
  "playerId": "bob_456",
  "playerName": "Bob",
  "ready": true
}

All clients:
- Display checkmark next to Bob's avatar
- Optionally show toast: "Bob is ready!"

2. Bob clicks "Ready" button again (toggle off)

Client → Server:
{
  "type": "toggle_ready"
}

Server updates Bob's ready_status: true → false

Server → All Clients:
{
  "type": "ready_status_changed",
  "playerId": "bob_456",
  "playerName": "Bob",
  "ready": false
}

All clients:
- Remove checkmark from Bob's avatar
```

---

## Example Kick Player Flow

```
1. Host (Alice) clicks on Bob's avatar in lobby
2. Alice clicks "Kick" button in confirmation dialog

Client → Server:
{
  "type": "kick_player",
  "playerId": "bob_456"
}

Server validates:
- Is requester (Alice) the host? ✓
- Is game in lobby state? ✓
- Is target (Bob) not the host? ✓
- Does Bob exist in game? ✓

Server removes Bob from game.players

Server → Bob only:
{
  "type": "player_kicked",
  "message": "You were removed from the game"
}

Bob's client:
- Shows modal: "You were removed from the game"
- Disconnects WebSocket
- Navigates to home screen

Server → All Other Clients:
{
  "type": "player_left",
  "playerId": "bob_456",
  "playerName": "Bob",
  "reason": "kicked"
}

Other clients:
- Remove Bob from player list
- Show notification: "Bob was kicked from the lobby"
```

---

## Frontend Store Integration

```javascript
// lobbyStore.js (Pinia)
export const useLobbyStore = defineStore('lobby', {
  state: () => ({
    players: [],  // Array of { id, name, avatarColor, readyStatus, totalScore }
    isHost: false,
    hostId: null
  }),

  actions: {
    toggleReady() {
      ws.send(JSON.stringify({ type: 'toggle_ready' }))
    },

    kickPlayer(playerId) {
      if (!this.isHost) {
        console.error('Only host can kick players')
        return
      }

      ws.send(JSON.stringify({
        type: 'kick_player',
        playerId
      }))
    },

    updatePlayerReady(playerId, ready) {
      const player = this.players.find(p => p.id === playerId)
      if (player) {
        player.readyStatus = ready
      }
    },

    addPlayer(playerData) {
      this.players.push({
        id: playerData.playerId,
        name: playerData.playerName,
        avatarColor: playerData.avatarColor,
        readyStatus: playerData.readyStatus || false,
        totalScore: playerData.totalScore || 0
      })
    },

    removePlayer(playerId) {
      const index = this.players.findIndex(p => p.id === playerId)
      if (index >= 0) {
        this.players.splice(index, 1)
      }
    }
  }
})

// WebSocket message handlers
if (data.type === 'ready_status_changed') {
  const lobbyStore = useLobbyStore()
  lobbyStore.updatePlayerReady(data.playerId, data.ready)
  showToast(`${data.playerName} is ${data.ready ? 'ready' : 'not ready'}`)
}

if (data.type === 'player_kicked') {
  showModal('You were removed from the game')
  ws.close()
  router.push('/')
}

if (data.type === 'player_joined') {
  const lobbyStore = useLobbyStore()
  lobbyStore.addPlayer(data)
}

if (data.type === 'player_left') {
  const lobbyStore = useLobbyStore()
  lobbyStore.removePlayer(data.playerId)
  const reason = data.reason === 'kicked' ? 'was kicked' : 'left'
  showToast(`${data.playerName} ${reason}`)
}
```

---

## Frontend Lobby Component

```vue
<!-- LobbyView.vue -->
<template>
  <div class="lobby">
    <h1>Game Lobby</h1>

    <!-- Players list with avatars -->
    <div class="players-grid">
      <div
        v-for="player in players"
        :key="player.id"
        class="player-card"
        @click="isHost && player.id !== hostId ? showKickDialog(player) : null"
      >
        <!-- Avatar -->
        <div class="avatar" :style="{ backgroundColor: player.avatarColor }">
          {{ getInitials(player.name) }}
        </div>

        <!-- Player name -->
        <span class="player-name">{{ player.name }}</span>

        <!-- Ready indicator -->
        <span v-if="player.readyStatus" class="ready-badge">✓ Ready</span>

        <!-- Host badge -->
        <span v-if="player.id === hostId" class="host-badge">Host</span>

        <!-- Kick option (host only, hover to show) -->
        <button
          v-if="isHost && player.id !== hostId"
          class="kick-btn"
          @click.stop="confirmKick(player)"
        >
          Kick
        </button>
      </div>
    </div>

    <!-- Ready button (non-host players) -->
    <button v-if="!isHost" @click="toggleReady" class="ready-btn">
      {{ currentPlayerReady ? 'Not Ready' : 'Ready' }}
    </button>

    <!-- Settings button (host only) -->
    <button v-if="isHost" @click="openSettings" class="settings-btn">
      Game Settings
    </button>

    <!-- Start game button (host only) -->
    <button v-if="isHost" @click="startGame" class="start-btn">
      Start Game
    </button>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useLobbyStore } from '@/stores/lobbyStore'
import { useGameStore } from '@/stores/gameStore'

const lobbyStore = useLobbyStore()
const gameStore = useGameStore()

const players = computed(() => lobbyStore.players)
const isHost = computed(() => lobbyStore.isHost)
const hostId = computed(() => lobbyStore.hostId)
const currentPlayerId = computed(() => gameStore.currentPlayerId)

const currentPlayerReady = computed(() => {
  const player = players.value.find(p => p.id === currentPlayerId.value)
  return player?.readyStatus || false
})

function getInitials(name) {
  return name.slice(0, 2).toUpperCase()
}

function toggleReady() {
  lobbyStore.toggleReady()
}

function confirmKick(player) {
  if (confirm(`Kick ${player.name} from the lobby?`)) {
    lobbyStore.kickPlayer(player.id)
  }
}

function openSettings() {
  // Open settings modal/panel
}

function startGame() {
  // Send start_game event (inherited from MVP)
}
</script>

<style scoped>
.avatar {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: bold;
  color: white;
  min-height: 44px; /* Touch-friendly (Constitution III) */
}

.player-card {
  cursor: pointer;
  position: relative;
}

.kick-btn {
  position: absolute;
  top: 4px;
  right: 4px;
  min-height: 44px; /* Touch-friendly */
}
</style>
```

---

## Edge Cases

**Ready status when host starts game**:
- Edge Case from spec: "Ready status is cosmetic only"
- Host can start game regardless of ready count
- No validation on ready status (FR-043: just an indicator)

**Kicking players during active game**:
- Edge Case: Host can only kick in lobby, not during gameplay
- Server returns `GAME_NOT_IN_LOBBY` error if attempted mid-game

**Host tries to kick themselves**:
- ✗ Rejected by server with `INVALID_TARGET` error
- Frontend should not show kick option for host's own avatar

**Player kicked has unsent chat messages**:
- Messages are not sent (WebSocket closed)
- Other players do not see unsent messages

**Avatar color assignment**:
- Colors assigned by player join order (index in players array)
- Formula: `AVATAR_COLORS[playerIndex % AVATAR_COLORS.length]`
- 10 colors available (spec requires 8+, FR-040)

**Player reconnects after being kicked**:
- Backend may allow rejoin (creates new player ID)
- Or backend may block rejoins (implementation choice)
- Spec does not specify, assume rejoin allowed with new player instance

---

## Success Criteria Validation

| Criteria | Implementation | Status |
|----------|----------------|--------|
| SC-008: Avatars visually distinct for 8 players | 10 color palette, distinct hues | ✓ |
| SC-011: Kick within 2 taps, removed in 2s | Click + confirm, WebSocket immediate | ✓ |
| FR-039: Colored avatar with initials | Avatar component with backgroundColor | ✓ |
| FR-040: Unique colors assigned | AVATAR_COLORS array, index-based assignment | ✓ |
| FR-041: Ready toggle button | `toggle_ready` event, button UI | ✓ |
| FR-042: Ready status indicator | Checkmark/badge when ready | ✓ |
| FR-043: Host can kick non-host | `kick_player` event, host-only validation | ✓ |
| FR-044: Kick confirmation dialog | `confirm()` before sending kick event | ✓ |
| FR-045: Kicked player notification | Modal + return to home | ✓ |
