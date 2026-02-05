# Implementation Plan: Core Playable Game (MVP) - Enhanced

**Branch**: `001-core-game-mvp` | **Date**: 2026-02-06 | **Updated**: 2026-02-06 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-core-game-mvp/spec.md`

## Summary

Build a production-ready "Impostor Who?" party game with enterprise-grade features. Core gameplay: host creates game, players join, one impostor is selected, players give clues, vote, see results. Enhanced with SQLite persistence, device-based reconnection, 30s disconnection timeout with auto-cleanup, first-turn impostor helper clues, and comprehensive clue validation to prevent duplicates and secret word leakage.

**Priority**: Reliability > Fun > Code quality

## Technical Context

**Language/Version**: Python 3.11+ (backend), JavaScript ES2022 (frontend)
**Primary Dependencies**: FastAPI, uvicorn, websockets, pydantic, Vue.js 3, Vuetify 3, Pinia, Tailwind CSS
**Storage**: SQLite database (`impostor_who.db`) for persistence and reconnection
**Testing**: Manual only (per constitution)
**Target Platform**: Web browsers on local network (Chrome, Safari, Firefox, Edge 2020+)
**Project Type**: Web application (separate frontend + backend)
**Performance Goals**: <1s state sync, <5s game creation, 8 concurrent players, <100ms validation
**Constraints**: LAN-only, no internet, device ID-based auth, 320px min viewport, 30s disconnect timeout
**Scale/Scope**: 3-8 players per game, multiple games per server, persistent across server restarts

## Constitution Check

*GATE: All principles verified compliant*

| Principle | Status | Verification |
|-----------|--------|--------------|
| I. Local-First Simplicity | ✅ PASS | No external APIs, SQLite storage, LAN-only |
| II. Clean Minimal Codebase | ✅ PASS | No tests, minimal deps, simple file structure (added database.py for persistence) |
| III. Mobile-First Responsive | ✅ PASS | Vuetify + Tailwind, 320px min, 44px touch targets |
| IV. Real-Time Multiplayer | ✅ PASS | FastAPI WebSocket, player ID by name+IP+device |
| V. Fun Over Features | ✅ PASS | Core loop polished, helper clues for balance, validation prevents frustration |

## Project Structure

### Documentation (this feature)

```text
specs/001-core-game-mvp/
├── plan.md              # This file (updated)
├── research.md          # Technology decisions (updated)
├── data-model.md        # Entities with device_id, helper_clue, timers (updated)
├── quickstart.md        # Updated with scripts
├── contracts/           # WebSocket messages (enhanced)
└── tasks.md             # Task list (reflects all features)
```

### Source Code (repository root)

```text
backend/
├── main.py              # FastAPI app, routes, WebSocket, background cleanup
├── game.py              # Game logic + timeout tracking + validation
├── models.py            # Pydantic models (device_id, helper_clue fields)
├── words.py             # Word lists with helper clues (dict structure)
└── database.py          # SQLite persistence layer (NEW)

frontend/
├── index.html           # Entry point
├── package.json         # Dependencies
├── vite.config.js       # Vite config (port 8080 proxy)
├── tailwind.config.js   # Tailwind configuration
└── src/
    ├── main.js          # Vue app initialization
    ├── App.vue          # Root component with router
    ├── router/
    │   └── index.js     # Vue Router setup
    ├── stores/
    │   └── game.js      # Pinia store (helperClue, reconnection state)
    ├── composables/
    │   └── useWebSocket.js  # WebSocket + reconnection handling
    ├── utils/
    │   └── device.js        # Device ID + session storage (NEW)
    ├── views/
    │   ├── HomeView.vue     # Create/Join + reconnection dialog
    │   ├── LobbyView.vue    # Waiting room
    │   └── GameView.vue     # Main game (helper clue display)
    └── components/
        ├── PlayerList.vue   # Players (shows disconnected state)
        ├── ClueInput.vue    # Clue input (validation errors)
        ├── ClueDisplay.vue  # Shows all submitted clues
        ├── VotingPanel.vue  # Vote for suspected impostor
        ├── RevealScreen.vue # Final results display
        └── ErrorToast.vue   # Error notifications

# Server management scripts (repository root)
start-servers.ps1        # Start both servers in new windows (NEW)
stop-servers.ps1         # Kill processes on ports 8080 and 5173 (NEW)

# Documentation
RECONNECTION.md          # Technical reconnection docs (NEW)
GAME_RULES.md            # Player-facing rules (NEW)
specs-changed.md         # Post-implementation change log (NEW)
```

**Structure Decision**: Web application with separate `backend/` and `frontend/` directories. Backend serves API, WebSocket, and manages SQLite database. Frontend is Vue.js SPA served by Vite. Added persistence layer and device tracking for reconnection.

## Complexity Tracking

> No violations to justify — design remains minimal despite enhancements. SQLite adds persistence while maintaining constitution's Local-First principle.

## Post-Implementation Enhancements

### 1. Database Persistence
- **Why**: Enable reconnection and survive server restarts
- **Schema**: 4 tables (games, players, clues, votes)
- **File**: `backend/database.py` (205 lines)

### 2. Device-Based Reconnection
- **Why**: Players can rejoin if disconnected (browser close, network issue)
- **Mechanism**: UUID in localStorage, matched against player records
- **Files**: `frontend/src/utils/device.js`, reconnection logic in WebSocket handler

### 3. Disconnection Timeout & Cleanup
- **Why**: Prevent game from blocking on disconnected players
- **Timeout**: 30 seconds grace period
- **Actions**: Auto-skip turn, remove timed-out players, end game if < 3 remain
- **Implementation**: Background task every 5 seconds in `main.py`

### 4. First-Turn Impostor Helper Clues
- **Why**: Balance gameplay when impostor goes first
- **Mechanism**: 5 helper clues per word, shown only to impostor on their turn
- **Example**: "pizza" → helper: "italian", "cheese", "round", "food", or "restaurant"
- **Files**: `words.py` (restructured), `GameView.vue` (helper display)

### 5. Clue Validation System
- **Why**: Prevent cheating and enhance game challenge
- **Rules**:
  - No duplicate clues
  - No reusing words from previous clues
  - No substring overlaps (e.g., "moon" blocks if "moonlight" was used)
  - Non-impostors cannot use secret word
  - Impostor cannot reuse helper clue
- **Function**: `is_clue_duplicate_or_partial()` in `game.py`
- **UX**: Inline errors in `ClueInput.vue`, specific conflict messages

## Updated Architecture

**Before (MVP)**:
- In-memory only
- Disconnect = remove player
- Host disconnect = game end
- No helper clues
- No validation

**After (Production-Ready)**:
- SQLite persistence
- Disconnect = 30s grace period
- Host can reconnect
- Helper clues for balance
- Smart validation (duplicates, secret word, helper clue)
- Auto-cleanup and game-end logic
