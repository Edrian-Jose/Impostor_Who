# Implementation Plan: Core Playable Game (MVP)

**Branch**: `001-core-game-mvp` | **Date**: 2026-02-06 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-core-game-mvp/spec.md`

## Summary

Build a minimum viable "Impostor Who?" party game playable on local network. Host creates a game with a 4-letter code, players join via the host's IP, one player is randomly assigned as impostor, players give clues and vote, then results are revealed. Real-time updates via WebSocket, mobile-first UI with Vue.js + Vuetify.

**Priority**: Working game > Code quality > Features

## Technical Context

**Language/Version**: Python 3.11+ (backend), JavaScript ES2022 (frontend)
**Primary Dependencies**: FastAPI, uvicorn, Vue.js 3, Vuetify 3, Pinia, Tailwind CSS
**Storage**: In-memory Python dict (no database for MVP)
**Testing**: Manual only (per constitution)
**Target Platform**: Web browsers on local network (Chrome, Safari, Firefox, Edge 2020+)
**Project Type**: Web application (separate frontend + backend)
**Performance Goals**: <1s state sync, <5s game creation, 8 concurrent players
**Constraints**: LAN-only, no internet, no auth, 320px min viewport
**Scale/Scope**: 3-8 players per game, single game session at a time per server

## Constitution Check

*GATE: All principles verified compliant*

| Principle | Status | Verification |
|-----------|--------|--------------|
| I. Local-First Simplicity | ✅ PASS | No external APIs, in-memory storage, LAN-only |
| II. Clean Minimal Codebase | ✅ PASS | No tests, minimal deps, simple file structure |
| III. Mobile-First Responsive | ✅ PASS | Vuetify + Tailwind, 320px min, 44px touch targets |
| IV. Real-Time Multiplayer | ✅ PASS | FastAPI WebSocket, player ID by name+IP |
| V. Fun Over Features | ✅ PASS | Core loop only, no variants, polished UX |

## Project Structure

### Documentation (this feature)

```text
specs/001-core-game-mvp/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (WebSocket messages)
└── tasks.md             # Phase 2 output (/speckit.tasks)
```

### Source Code (repository root)

```text
backend/
├── main.py              # FastAPI app, HTTP routes, WebSocket endpoint
├── game.py              # Game logic (create, join, start, clue, vote, reveal)
├── models.py            # Pydantic models for game state
└── words.py             # Hardcoded word lists (Food, Animals)

frontend/
├── index.html           # Entry point
├── package.json         # Dependencies
├── vite.config.js       # Vite configuration
├── tailwind.config.js   # Tailwind configuration
└── src/
    ├── main.js          # Vue app initialization
    ├── App.vue          # Root component with router
    ├── router/
    │   └── index.js     # Vue Router setup
    ├── stores/
    │   └── game.js      # Pinia store for game state
    ├── composables/
    │   └── useWebSocket.js  # WebSocket connection handling
    ├── views/
    │   ├── HomeView.vue     # Create/Join game screen
    │   ├── LobbyView.vue    # Waiting room before game starts
    │   └── GameView.vue     # Main game (word reveal, clues, voting, results)
    └── components/
        ├── PlayerList.vue   # List of players in lobby/game
        ├── ClueInput.vue    # Text input for giving clues
        ├── ClueDisplay.vue  # Shows all submitted clues
        ├── VotingPanel.vue  # Vote for suspected impostor
        └── RevealScreen.vue # Final results display
```

**Structure Decision**: Web application with separate `backend/` and `frontend/` directories. Backend serves API and WebSocket; frontend is a Vue.js SPA served by Vite in dev, static files in prod.

## Complexity Tracking

> No violations to justify — design is minimal and constitution-compliant.
