<!--
SYNC IMPACT REPORT
==================
Version change: N/A → 1.0.0 (Initial creation)

Modified principles: N/A (Initial document)

Added sections:
- Core Principles (5): Local-First Simplicity, Clean Minimal Codebase,
  Mobile-First Responsive Design, Real-Time Multiplayer, Fun Over Features
- Technology Stack
- Development Guidelines
- Governance

Removed sections: N/A

Templates requiring updates:
- ✅ plan-template.md - Constitution Check section is generic, no changes needed
- ✅ spec-template.md - No constitution-specific references, compatible
- ✅ tasks-template.md - Test references are marked OPTIONAL (aligns with "No tests required")

Follow-up TODOs: None
-->

# Impostor Who Constitution

## Core Principles

### I. Local-First Simplicity

The game runs entirely on local network (LAN/intranet) with zero external dependencies.

- Game MUST operate without internet connectivity, cloud services, or external APIs
- Players connect via host's private IP address (192.168.x.x or 10.x.x.x ranges)
- Session data storage MUST use SQLite or in-memory database only
- No telemetry, analytics, or external service calls permitted

**Rationale**: Party games should work anywhere—basements, cabins, planes. Network
reliability and privacy are guaranteed when everything stays local.

### II. Clean Minimal Codebase

Prioritize simplicity and rapid iteration over engineering perfection.

- No automated tests required—manual testing during development is sufficient
- Code MUST be simple and readable; avoid clever abstractions
- Dependencies MUST be minimal—only add what is strictly necessary
- Each file SHOULD have a single, clear responsibility

**Rationale**: This is a fun party game, not enterprise software. Speed of development
and ease of understanding trump comprehensive test coverage.

### III. Mobile-First Responsive Design

All interfaces MUST work seamlessly on phones (primary) and laptops (secondary).

- Minimum supported viewport: 320px width
- Touch-friendly controls: large tap targets (44px+), swipe gesture support
- Frontend stack: Vue.js SPA with Vuetify or PrimeVue component library
- Styling: Tailwind CSS for utility-first approach
- UI MUST be usable with one hand on a phone

**Rationale**: Players will primarily use their phones. The host might use a laptop
for the main display, but phone experience is the priority.

### IV. Real-Time Multiplayer

Game state updates MUST be instant across all connected players.

- WebSocket MUST be used for real-time bidirectional communication
- Backend: Python with FastAPI for game logic and state management
- Player identification: name + device IP (no accounts required)
- Host player controls all game flow: start game, advance phases, end game
- Connection loss SHOULD allow graceful reconnection within reasonable timeout

**Rationale**: The magic of party games is the shared real-time experience. Delays
kill the fun. WebSocket ensures instant feedback for all players.

### V. Fun Over Features

Core gameplay MUST be polished before any variant or enhancement is added.

- The basic game loop (join → get word → give clues → vote → reveal) MUST work
  flawlessly before adding variants
- UI MUST provide clear feedback: who gave clues, vote tallies, dramatic reveals
- Target player count: 3–8 players for optimal experience
- Round duration target: under 5 minutes per game
- Features that don't directly increase fun SHOULD be rejected

**Rationale**: A simple game that works perfectly beats a feature-rich game that
frustrates players. Ship fun first.

## Technology Stack

Canonical technology choices derived from core principles:

| Layer | Technology | Principle |
|-------|------------|-----------|
| Backend Framework | FastAPI (Python) | IV. Real-Time Multiplayer |
| Real-Time Communication | WebSocket | IV. Real-Time Multiplayer |
| Database | SQLite / In-Memory | I. Local-First Simplicity |
| Frontend Framework | Vue.js (SPA) | III. Mobile-First Responsive |
| UI Components | Vuetify or PrimeVue | III. Mobile-First Responsive |
| Styling | Tailwind CSS | III. Mobile-First Responsive |
| Testing | Manual only | II. Clean Minimal Codebase |

## Development Guidelines

Guidelines aligned with constitution principles:

1. **Start with the happy path** - Get basic gameplay working before handling edge cases
2. **Test on phones first** - If it works on mobile, it'll work on desktop
3. **One feature at a time** - Complete and polish before moving to the next
4. **Delete before abstracting** - Remove unused code; don't create "reusable" utilities
   until the third use case appears
5. **Local testing** - Run the server, connect with phones on the same network, play

## Governance

- Constitution amendments require updating this document with version increment
- All features MUST align with **Local-First Simplicity** and **Fun Over Features**
  principles—these are non-negotiable
- When principles conflict, prioritize in order: V (Fun) → I (Local) → IV (Real-Time)
  → III (Mobile) → II (Clean Code)
- Code review: verify new code doesn't introduce external dependencies or break
  local-only operation

**Version**: 1.0.0 | **Ratified**: 2026-02-05 | **Last Amended**: 2026-02-05
