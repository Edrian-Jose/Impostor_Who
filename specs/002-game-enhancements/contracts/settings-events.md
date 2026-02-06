# Settings Events

WebSocket events for game settings configuration.

---

## Client → Server

### `update_settings`

Host updates game settings before starting the game.

**Authorization**: Host only (validated on backend)

**Timing**: Only allowed when `game.state == "lobby"`

**Payload**:
```json
{
  "type": "update_settings",
  "settings": {
    "category": "Movies",
    "customWords": null,
    "clueRounds": 2,
    "clueTimer": "15s",
    "voteTimer": "60s",
    "scoringEnabled": true
  }
}
```

**Field Validation**:
| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `category` | `string` | Yes | Enum: `"Food"`, `"Animals"`, `"Movies"`, `"Objects"`, `"Sports"`, `"Custom"` |
| `customWords` | `string[]` or `null` | No | If `category == "Custom"`, must have at least 10 words |
| `clueRounds` | `number` | Yes | Integer: `1`, `2`, or `3` |
| `clueTimer` | `string` | Yes | Enum: `"Off"`, `"10s"`, `"15s"`, `"30s"` |
| `voteTimer` | `string` | Yes | Enum: `"30s"`, `"60s"`, `"90s"`, `"Unlimited"` |
| `scoringEnabled` | `boolean` | Yes | `true` or `false` |

**Success Response**: Server broadcasts `settings_updated` to all players

**Error Responses**:
```json
// Non-host tried to update settings
{
  "type": "error",
  "message": "Only the host can update game settings",
  "code": "UNAUTHORIZED"
}

// Invalid custom word list
{
  "type": "error",
  "message": "Custom word list must contain at least 10 words",
  "code": "INVALID_SETTINGS"
}

// Invalid enum value
{
  "type": "error",
  "message": "Invalid category: 'Vehicles'. Must be one of: Food, Animals, Movies, Objects, Sports, Custom",
  "code": "INVALID_SETTINGS"
}

// Settings changed during active game
{
  "type": "error",
  "message": "Cannot change settings during an active game",
  "code": "GAME_NOT_IN_LOBBY"
}
```

---

## Server → Client

### `settings_updated`

Broadcast to all players when host updates settings.

**Trigger**: After host successfully calls `update_settings`

**Payload**:
```json
{
  "type": "settings_updated",
  "settings": {
    "category": "Movies",
    "customWords": null,
    "clueRounds": 2,
    "clueTimer": "15s",
    "voteTimer": "60s",
    "scoringEnabled": true
  },
  "updatedBy": "player_123",
  "updatedByName": "Alice"
}
```

**Frontend Action**:
- Update settings display in lobby
- Show toast notification: "Alice updated game settings"
- If non-host, display updated settings (read-only)

---

## Example Flow

```
1. Host (Alice) opens settings panel in lobby
2. Alice selects:
   - Category: Movies
   - Clue Rounds: 2
   - Clue Timer: 15s
   - Vote Timer: 60s
   - Scoring: Enabled
3. Alice clicks "Save Settings"

Client → Server:
{
  "type": "update_settings",
  "settings": {
    "category": "Movies",
    "customWords": null,
    "clueRounds": 2,
    "clueTimer": "15s",
    "voteTimer": "60s",
    "scoringEnabled": true
  }
}

Server validates:
- Is Alice the host? ✓
- Is game in lobby state? ✓
- Is category valid? ✓
- Are all enum values valid? ✓
- If category == "Custom", are there 10+ words? N/A ✓

Server → All Clients:
{
  "type": "settings_updated",
  "settings": { ... },
  "updatedBy": "alice_123",
  "updatedByName": "Alice"
}

All clients:
- Update settings state in Pinia store
- Show "Alice updated game settings" notification
- Update lobby UI to reflect new settings
```

---

## Custom Word List Example

```
Client → Server:
{
  "type": "update_settings",
  "settings": {
    "category": "Custom",
    "customWords": [
      "banana", "apple", "grape", "orange", "mango",
      "kiwi", "peach", "plum", "cherry", "melon"
    ],
    "clueRounds": 1,
    "clueTimer": "Off",
    "voteTimer": "Unlimited",
    "scoringEnabled": false
  }
}

Server validates:
- customWords.length >= 10? ✓ (exactly 10)
- All words are non-empty strings? ✓

Server → All Clients:
{
  "type": "settings_updated",
  "settings": { ... }
}
```

---

## Frontend Store Integration

```javascript
// gameSettingsStore.js (Pinia)
export const useGameSettingsStore = defineStore('gameSettings', {
  state: () => ({
    category: 'Food',
    customWords: null,
    clueRounds: 1,
    clueTimer: 'Off',
    voteTimer: '60s',
    scoringEnabled: false
  }),

  actions: {
    updateSettings(settings) {
      // Send to server (host only)
      ws.send(JSON.stringify({
        type: 'update_settings',
        settings
      }))
    },

    applySettingsUpdate(settings) {
      // Receive from server broadcast
      Object.assign(this, settings)
    }
  }
})

// WebSocket message handler
if (data.type === 'settings_updated') {
  const settingsStore = useGameSettingsStore()
  settingsStore.applySettingsUpdate(data.settings)

  showToast(`${data.updatedByName} updated game settings`)
}
```

---

## Validation Rules Reference

From feature spec functional requirements:

- **FR-001**: Settings panel accessible only to host
- **FR-002**: Category must be one of 6 valid options
- **FR-003**: Clue rounds must be 1, 2, or 3
- **FR-004**: Clue timer must be Off, 10s, 15s, or 30s
- **FR-005**: Vote timer must be 30s, 60s, 90s, or Unlimited
- **FR-008**: Custom category requires at least 10 words
- **FR-009**: Non-host players cannot modify settings

---

## Edge Cases

**Host changes settings after players joined**:
- ✓ Allowed - settings can be changed any time in lobby
- All players see updated settings via `settings_updated` broadcast

**Host changes category from Custom to Food**:
- ✓ Allowed - `customWords` field ignored when `category != "Custom"`
- Server may clear `customWords` or leave as-is (ignored during game start)

**Non-host player tries to update settings**:
- ✗ Rejected - server returns `UNAUTHORIZED` error
- Frontend should prevent this (hide settings panel for non-host)

**Settings updated mid-game**:
- ✗ Rejected - server returns `GAME_NOT_IN_LOBBY` error
- Settings can only be changed in lobby (Edge Case from spec)
