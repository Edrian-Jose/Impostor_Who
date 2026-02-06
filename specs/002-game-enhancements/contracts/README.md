# API Contracts: Enhanced Game Experience

**Feature**: 002-game-enhancements | **Phase**: 1 - Design | **Date**: 2026-02-06

This directory contains WebSocket API contracts for all new events introduced in the game enhancements feature.

---

## Overview

The game uses **WebSocket** for all real-time bidirectional communication between frontend (Vue.js) and backend (FastAPI).

**Connection**: `ws://[host]:8080/ws/{game_code}/{player_id}`

All events follow this structure:

```json
{
  "type": "event_name",
  "...": "event-specific fields"
}
```

---

## Contract Files

| File | Description |
|------|-------------|
| [settings-events.md](./settings-events.md) | Game settings configuration and updates |
| [timer-events.md](./timer-events.md) | Clue timer and vote timer events |
| [chat-events.md](./chat-events.md) | Lobby chat messages and emoji reactions |
| [scoring-events.md](./scoring-events.md) | Scoring updates and leaderboard sync |
| [lobby-events.md](./lobby-events.md) | Ready status, kick player, avatar updates |

---

## Event Categories

### Client → Server (Frontend sends)

**Settings** (Host only):
- `update_settings` - Host updates game settings

**Chat/Lobby**:
- `chat_message` - Player sends chat message
- `emoji_reaction` - Player sends emoji reaction
- `toggle_ready` - Player toggles ready status

**Gameplay**:
- `submit_clue` - Player submits clue (extended to handle timer stop)
- `submit_vote` - Player submits vote (inherited from MVP)

**Host Actions**:
- `kick_player` - Host kicks a player from lobby

### Server → Client (Backend broadcasts)

**Settings**:
- `settings_updated` - Broadcast updated settings to all players

**Timer**:
- `timer_start` - Timer started for current player
- `timer_tick` - Timer countdown tick (every 1 second)
- `timer_expired` - Timer reached 0, player auto-skipped

**Chat/Lobby**:
- `chat_message` - Broadcast chat message to all players
- `emoji_reaction` - Broadcast emoji reaction to all players
- `ready_status_changed` - Player ready status updated
- `player_kicked` - Player was kicked from lobby

**Scoring**:
- `scores_update` - Scores updated after game ends
- `leaderboard_update` - Leaderboard recalculated

**Game State** (inherited from MVP, extended):
- `game_state` - Full game state sync (includes settings, scores, etc.)
- `player_joined` - Player joined lobby (includes avatar color)
- `player_left` - Player left game

---

## Error Handling

All events may return an error response:

```json
{
  "type": "error",
  "message": "Human-readable error message",
  "code": "ERROR_CODE"
}
```

**Error Codes**:
- `UNAUTHORIZED` - Non-host tried to update settings or kick player
- `INVALID_SETTINGS` - Settings validation failed (e.g., custom words < 10)
- `TIMER_NOT_ACTIVE` - Tried to interact with timer when none exists
- `PLAYER_NOT_FOUND` - Referenced player_id doesn't exist
- `GAME_NOT_IN_LOBBY` - Tried lobby-only action during active game

---

## Validation Summary

| Event | Required Fields | Validation Rules |
|-------|-----------------|------------------|
| `update_settings` | category, clue_rounds, clue_timer, vote_timer, scoring_enabled | Host only, category enum, rounds 1-3, timer enums |
| `chat_message` | content | 1-200 chars, no rate limiting |
| `emoji_reaction` | emoji | Must be one of supported emojis |
| `toggle_ready` | (none) | Only in lobby state |
| `kick_player` | player_id | Host only, target not host, lobby only |

---

## Success Criteria Mapping

| Success Criteria | Related Events |
|------------------|----------------|
| SC-002: Timer sync within 500ms | `timer_start`, `timer_tick` |
| SC-004: Vote count updates within 1s | `vote_progress` (from MVP) |
| SC-007: Leaderboard updates within 1s | `scores_update`, `leaderboard_update` |
| SC-009: Emoji reactions within 1s | `emoji_reaction` |
| SC-010: Chat messages within 1s | `chat_message` |

---

**Next**: See individual contract files for detailed event schemas and examples.
