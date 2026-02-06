# Implementation Plan: Enhanced Game Experience

**Branch**: `002-game-enhancements` | **Date**: 2026-02-06 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-game-enhancements/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build on the core MVP (spec 001) to add polish and configurable options including: host-controlled game settings (category, rounds, timers), visual countdown timers with auto-skip, enhanced voting UI with animated reveals, clue history during voting, optional scoring system with leaderboards, lobby enhancements (avatars, ready status, chat, emoji reactions), and expanded word categories with 50+ words each (Food, Animals, Movies, Objects, Sports, Custom).

## Technical Context

**Language/Version**: Python 3.9+ (backend), Node.js with Vue.js 3 (frontend)
**Primary Dependencies**: FastAPI, WebSocket (backend); Vue.js 3 (Composition API), Vite, Tailwind CSS, Pinia (frontend)
**Storage**: SQLite for game state persistence (reconnection support)
**Testing**: Manual testing only (per constitution principle II)
**Target Platform**: Local network (LAN/intranet), modern browsers on phones (primary) and laptops (secondary)
**Project Type**: Web application (backend + frontend)
**Performance Goals**: Real-time WebSocket updates within 500ms, timer synchronization within 500ms accuracy, vote reveal animation completes in <5s, UI updates within 1s of events
**Constraints**: Mobile-first (320px minimum viewport), local-only (no internet/external APIs), offline-capable, touch-friendly (44px+ tap targets), one-hand phone usability
**Scale/Scope**: 3-8 players per game, under 5 minutes per round, 50+ words per category, support for 10+ consecutive games without word repetition

**New Technical Unknowns Requiring Research**:
- **Audio/Haptics**: NEEDS CLARIFICATION - Web Audio API implementation for timer beep, Vibration API for mobile haptic feedback at 5s warning
- **Animations**: NEEDS CLARIFICATION - Animation library/approach for vote reveal (CSS transitions, Vue transitions, or animation library like GSAP)
- **Chat Storage**: NEEDS CLARIFICATION - In-memory chat messages vs. SQLite persistence strategy
- **Score Persistence**: NEEDS CLARIFICATION - Session-based score storage mechanism (in-memory with WebSocket sync vs. SQLite)
- **Avatar Colors**: NEEDS CLARIFICATION - Color palette generation/assignment algorithm for 8+ distinct colors
- **Timer Synchronization**: NEEDS CLARIFICATION - Server-authoritative timer vs. client-side countdown with server checkpoints

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Local-First Simplicity ✅ PASS

- All features operate on local network only (no external dependencies)
- Settings, chat, scoring, timers all use existing WebSocket + SQLite infrastructure
- No cloud services, analytics, or external APIs introduced
- Custom word lists stored locally (no online word databases)

**Verdict**: Full compliance. All enhancements maintain local-only operation.

### Principle II: Clean Minimal Codebase ⚠️ CONCERN → ✅ MITIGATED

**Concern**: Feature spec includes 7 user stories spanning multiple domains (settings, timers, voting, chat, scoring, avatars, word lists). Risk of adding complexity too quickly.

**Mitigation**:
- Use constitution-mandated manual testing (no test infrastructure added)
- Prioritize incremental implementation (P1 → P2 → P3 → P4)
- Leverage existing patterns from MVP (WebSocket events, Pinia stores, Vue components)
- Keep each enhancement isolated (separate Vue components/stores per feature area)

**Verdict**: Acceptable if implemented incrementally following priority order.

### Principle III: Mobile-First Responsive Design ✅ PASS

- All UI enhancements designed for mobile-first experience:
  - Settings panel: touch-friendly toggles and selectors
  - Timers: large visible countdown with haptic feedback
  - Chat: scrollable feed with 44px+ tap targets
  - Clue history: vertical scroll for mobile review
  - Emoji reactions: large tap targets for emoji selector
- Success criteria explicitly verify mobile performance (SC-006: scroll 20+ clues without lag)

**Verdict**: Full compliance with mobile-first design principle.

### Principle IV: Real-Time Multiplayer ✅ PASS

- All new features use WebSocket for instant synchronization:
  - Timer countdown synced across all clients (<500ms accuracy)
  - Vote progress updated in real-time as players vote
  - Chat messages broadcast instantly to all players
  - Emoji reactions appear within 1 second across devices
  - Settings changes propagated to all players before game starts

**Verdict**: Full compliance. Real-time experience maintained for all enhancements.

### Principle V: Fun Over Features ✅ PASS

**Prerequisite**: Assumes MVP (spec 001-core-game-mvp) is fully complete and polished.

**Justification for each enhancement**:
- **Settings (P1)**: Enables customization for different group preferences, increases replay value
- **Timers (P2)**: Adds urgency and pacing, prevents slow players from stalling
- **Voting UI (P2)**: Makes reveal more dramatic and engaging (core party game moment)
- **Clue History (P2)**: Critical for strategy, improves gameplay depth
- **Scoring (P3)**: Adds competitive element for groups wanting leaderboards
- **Lobby (P3)**: Improves pre-game social experience, reduces wait time boredom
- **Word Variety (P4)**: Prevents repetition over many sessions, keeps game fresh

**Verdict**: All features directly enhance fun. Priority order (P1-P4) ensures core gameplay polish before optional extras.

### Governance Compliance

**Conflict Resolution**: No principle conflicts detected.

**Dependency Review**: No external dependencies introduced. All features use existing FastAPI, Vue.js, WebSocket, SQLite stack.

**GATE STATUS**: ✅ PASS - Proceed to Phase 0 research.

---

### Post-Design Re-evaluation

**Date**: 2026-02-06 | **Phase**: After Phase 1 Design Completion

After completing research, data modeling, and API contracts, re-evaluating constitution compliance:

#### Principle I: Local-First Simplicity ✅ PASS

**Design Decisions**:
- Chat messages: In-memory only (no external chat service)
- Emoji reactions: Fire-and-forget broadcast (ephemeral)
- Scores: In-memory with WebSocket sync (no external scoring service)
- Timer sync: Server-authoritative with WebSocket ticks (no NTP servers)
- Audio/Haptics: Native browser APIs (Web Audio API, Vibration API - zero external dependencies)

**Verdict**: Full compliance maintained. All features remain local-only.

#### Principle II: Clean Minimal Codebase ✅ PASS

**Design Decisions**:
- Animations: Vue built-in `<Transition>` components (rejected GSAP, Framer Motion)
- Audio: Simple Web Audio API oscillator (rejected Howler.js library)
- Timer: Server-authoritative with client display (simple hybrid, no complex clock sync)
- Chat storage: In-memory list with 100-message cap (no database schema changes)
- Avatar colors: Predefined 10-color array (no generation algorithm)

**Dependencies Added**: Zero (all solutions use built-in APIs)

**Verdict**: Full compliance. Design prioritized simplicity over engineering sophistication.

#### Principle III: Mobile-First Responsive Design ✅ PASS

**Design Decisions**:
- All buttons: 44px+ tap targets specified in contracts
- Chat: Scrollable feed with auto-scroll to latest
- Clue history: Scrollable on mobile (tested for 20+ clues)
- Emoji reactions: Large tap targets, stacked vertically for mobile visibility
- Timer: Large visual countdown, haptic feedback on mobile
- Vote reveal: GPU-accelerated CSS transitions (smooth on mobile)

**Verdict**: Full compliance. All features designed for mobile-first experience.

#### Principle IV: Real-Time Multiplayer ✅ PASS

**Design Decisions**:
- Settings updates: Broadcast via WebSocket within 1s
- Chat messages: WebSocket broadcast within 1s (SC-010)
- Emoji reactions: WebSocket broadcast within 1s (SC-009)
- Timer ticks: Sent every 1 second, clients sync within 500ms (SC-002)
- Vote progress: Real-time updates within 1s (SC-004)
- Scores: Broadcast within 1s of game end (SC-007)

**Verdict**: Full compliance. All success criteria for real-time sync met.

#### Principle V: Fun Over Features ✅ PASS

**Design Decisions**:
- Incremental implementation: P1 → P2 → P3 → P4 priority order ensures core features first
- Settings (P1) enables customization before adding complexity
- Timers (P2) add urgency to core gameplay loop
- Voting UI (P2) makes reveals more dramatic (key party game moment)
- Scoring (P3) is optional toggle (doesn't interfere with basic gameplay)
- Lobby (P3) improves social experience (wait time engagement)
- Word lists (P4) lowest priority (content expansion, not mechanics)

**Verdict**: Full compliance. Priority order ensures fun-enhancing features ship first.

### Final Gate Status

**Constitution Compliance**: ✅ ALL PRINCIPLES PASS

**Summary**: Design phase maintained all constitution principles. Zero external dependencies added. All features use existing tech stack (FastAPI, Vue.js, WebSocket, SQLite) with built-in browser APIs. Implementation can proceed following priority order (P1 → P2 → P3 → P4).

**Recommendation**: Proceed to Phase 2 (Tasks generation via `/speckit.tasks` command).

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
backend/                   # Python/FastAPI game server
├── main.py                # FastAPI app with WebSocket endpoints
├── game.py                # Core game logic and state management
├── models.py              # Data models (Game, Player, GameSettings, etc.)
├── database.py            # SQLite persistence layer
├── words.py               # Word lists and helper clues
└── requirements.txt       # Python dependencies

frontend/                  # Vue.js single-page application
├── src/
│   ├── components/        # Vue components (settings panels, timers, chat, etc.)
│   ├── views/             # Page views (Home, Lobby, Game, etc.)
│   ├── stores/            # Pinia state management (game, settings, chat, scores)
│   ├── composables/       # Reusable composition functions (WebSocket, timers)
│   └── utils/             # Utilities (device ID, color assignment, etc.)
├── package.json           # Frontend dependencies
└── vite.config.js         # Vite build configuration

specs/002-game-enhancements/  # This feature's documentation
├── spec.md                   # Feature specification
├── plan.md                   # This file
├── research.md               # Phase 0 output (to be created)
├── data-model.md             # Phase 1 output (to be created)
├── quickstart.md             # Phase 1 output (to be created)
└── contracts/                # Phase 1 output (to be created)
```

**Structure Decision**: Web application architecture with separate backend (Python/FastAPI) and frontend (Vue.js) directories. This feature will extend existing MVP components in both layers:

**Backend Extensions**:
- `models.py`: Add GameSettings, ScoreRecord, ChatMessage models
- `game.py`: Extend game state with settings, scoring logic, chat handling
- `words.py`: Expand word lists to 50+ per category, add new categories (Movies, Objects, Sports)
- `main.py`: Add WebSocket events for timers, chat, settings updates, scoring

**Frontend Extensions**:
- `components/`: New components for SettingsPanel, ClueTimer, ChatBox, EmojiSelector, Leaderboard, VoteRevealAnimation
- `stores/`: New Pinia stores for gameSettings, chatStore, scoreStore
- `composables/`: New composables for useTimer, useAnimation
- `views/`: Extend Lobby.vue and Game.vue with new UI features

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

N/A - No constitution violations detected. All checks passed.
