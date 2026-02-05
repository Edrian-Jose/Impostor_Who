# Research: Core Playable Game (MVP)

**Feature**: 001-core-game-mvp
**Date**: 2026-02-06

## Overview

Technology choices are pre-defined by the project constitution. This document records the rationale and confirms no NEEDS CLARIFICATION items remain.

## Technology Decisions

### Backend Framework: FastAPI

**Decision**: Use FastAPI with Python 3.11+

**Rationale**:
- Constitution mandates Python + FastAPI for backend (Principle IV)
- Native WebSocket support via `websockets` library
- Pydantic integration for request/response validation
- Minimal boilerplate, fast development
- uvicorn as ASGI server for production-ready performance

**Alternatives Considered**:
- Flask + Flask-SocketIO: More setup required, less modern async support
- Django Channels: Overkill for simple game, heavier dependencies

### Real-Time Communication: WebSocket

**Decision**: Single WebSocket endpoint per player connection

**Rationale**:
- Constitution mandates WebSocket (Principle IV)
- Bidirectional communication needed for instant updates
- All game events (join, clue, vote, phase change) broadcast via WebSocket
- HTTP REST only for initial game creation/join handshake

**Implementation Pattern**:
- Client connects to `ws://{host}:8000/ws/{game_code}/{player_name}`
- Server maintains dict of active connections per game
- Broadcast function sends JSON messages to all players in a game

### State Management: In-Memory Dict

**Decision**: Python dict keyed by game code, no persistence

**Rationale**:
- User constraint: "In-memory game state (no persistence needed for MVP)"
- Constitution allows in-memory (Principle I)
- Games are ephemeral party sessions, no need to survive server restart
- Simplest possible implementation

**Structure**:
```python
games: dict[str, GameSession] = {}  # game_code -> GameSession
```

### Frontend Framework: Vue.js 3 + Vuetify 3

**Decision**: Vue 3 Composition API with Vuetify component library

**Rationale**:
- Constitution mandates Vue.js SPA with Vuetify or PrimeVue (Principle III)
- Vuetify provides Material Design components optimized for mobile
- Built-in touch-friendly components (buttons, cards, lists)
- Tailwind CSS for custom utility styling

**Alternatives Considered**:
- PrimeVue: Also good, but Vuetify has better mobile defaults
- Plain Vue + custom CSS: More work, less polished result

### Build Tool: Vite

**Decision**: Vite for frontend development and build

**Rationale**:
- Standard for Vue 3 projects
- Fast hot module replacement (HMR)
- Simple configuration
- Produces optimized static files for production

### State Management (Frontend): Pinia

**Decision**: Pinia store for reactive game state

**Rationale**:
- Official Vue 3 state management
- Simple API, works well with Composition API
- Single store for all game state (players, phase, clues, votes)

## WebSocket Message Protocol

**Decision**: JSON messages with `type` field for routing

**Format**:
```json
{
  "type": "event_name",
  "payload": { ... }
}
```

**Event Types** (Server → Client):
- `player_joined` - New player entered lobby
- `player_left` - Player disconnected
- `game_started` - Game began, includes word/impostor assignment
- `clue_submitted` - Player gave a clue
- `turn_changed` - Next player's turn
- `voting_started` - Clue round ended, voting began
- `vote_cast` - A player voted (count only, not who)
- `voting_ended` - All votes in or timeout
- `game_revealed` - Final results
- `game_reset` - Returned to lobby

**Event Types** (Client → Server):
- `submit_clue` - Player submits their clue
- `cast_vote` - Player votes for suspected impostor
- `start_game` - Host starts the game
- `end_voting` - Host force-ends voting
- `play_again` - Host resets to lobby

## Open Questions Resolved

| Question | Resolution |
|----------|------------|
| UI component library? | Vuetify 3 (better mobile defaults) |
| State persistence? | None (in-memory only per user constraint) |
| WebSocket library? | FastAPI native WebSocket support |
| How to get host IP? | Python `socket.gethostbyname()` at startup |

## No Remaining Clarifications

All technical decisions are resolved. Ready for Phase 1 design.
