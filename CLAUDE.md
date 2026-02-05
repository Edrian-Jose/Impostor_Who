# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Impostor_Who** is a local-network multiplayer party game where players give clues about a secret word while one impostor tries to blend in without knowing it.

### Current State

This repository contains a **production-ready implementation** of the core game MVP:

**Implementation:**
- [backend/](backend/) - Python/FastAPI server with WebSocket support and SQLite persistence
- [frontend/](frontend/) - Vue.js SPA with Tailwind CSS and mobile-first responsive design
- [start-servers.ps1](start-servers.ps1) - Launch both servers for local network play
- [stop-servers.ps1](stop-servers.ps1) - Stop running servers

**Documentation:**
- [README.md](README.md) - Original research on party game variants and edge cases
- [GAME_RULES.md](GAME_RULES.md) - Simplified rules for the implemented game version
- [RECONNECTION.md](RECONNECTION.md) - Technical documentation for reconnection system
- [.specify/memory/constitution.md](.specify/memory/constitution.md) - Project principles and governance (v1.0.0)

**Specifications:**
- [specs/001-core-game-mvp/](specs/001-core-game-mvp/) - Complete specification, plan, and tasks for the MVP feature

## Speckit System

The repository uses a specification-driven workflow managed through the `.specify/` and `.claude/commands/` directories.

### Available Speckit Commands

Invoke these through the Skill tool or by referencing the command files:

- **speckit.constitution** - Create or update project constitution (core principles, governance)
- **speckit.specify** - Build feature specifications from user requirements
- **speckit.plan** - Create implementation plans with step-by-step approach
- **speckit.tasks** - Generate task breakdowns from specifications or plans
- **speckit.checklist** - Create validation checklists for features
- **speckit.clarify** - Interactive clarification of ambiguous requirements
- **speckit.analyze** - Analyze existing features or codebase patterns
- **speckit.implement** - Execute implementation based on approved plans
- **speckit.taskstoissues** - Convert task lists to GitHub issues

### Speckit Workflow

1. **Define principles** → `speckit.constitution` - Establish project governance
2. **Specify feature** → `speckit.specify` - Document user scenarios and requirements
3. **Create plan** → `speckit.plan` - Design implementation approach
4. **Break into tasks** → `speckit.tasks` - Generate actionable work items
5. **Implement** → `speckit.implement` - Execute the plan with validation

### Repository Structure

```
backend/                      # Python/FastAPI game server
├── main.py                   # FastAPI application with WebSocket endpoints
├── game.py                   # Core game logic and state management
├── models.py                 # Data models (Game, Player, etc.)
├── database.py               # SQLite persistence layer
├── words.py                  # Word lists and helper clues
└── requirements.txt          # Python dependencies

frontend/                     # Vue.js single-page application
├── src/
│   ├── components/           # Vue components
│   ├── views/                # Page views (Home, Lobby, Game, etc.)
│   ├── stores/               # Pinia state management
│   ├── composables/          # Reusable composition functions (WebSocket, etc.)
│   └── utils/                # Utilities (device ID management, etc.)
├── package.json              # Frontend dependencies
└── vite.config.js            # Vite build configuration

.specify/                     # Speckit framework
├── memory/
│   └── constitution.md       # Project constitution v1.0.0
├── scripts/powershell/       # Helper scripts for speckit workflow
└── templates/                # Templates for specs, plans, tasks, checklists

.claude/commands/             # Speckit command definitions (agent instructions)

specs/                        # Feature specifications
└── 001-core-game-mvp/        # Core MVP feature (complete)
    ├── spec.md               # Requirements and user stories
    ├── plan.md               # Implementation plan
    ├── tasks.md              # Task breakdown
    └── checklists/           # Validation checklists
```

## Tech Stack

The project follows the [constitution](.specify/memory/constitution.md) principles for technology choices:

**Backend:**
- Python 3.9+ with FastAPI framework
- WebSocket for real-time bidirectional communication
- SQLite for persistent game state (reconnection support)
- Uvicorn ASGI server

**Frontend:**
- Vue.js 3 (Composition API) with Vite build tool
- Tailwind CSS for styling (mobile-first responsive)
- Pinia for state management
- Native WebSocket API for real-time updates

**Development:**
- No automated tests (manual testing only per constitution)
- PowerShell scripts for server management
- Local network only (no external dependencies)

## Working With This Repository

### Running the Game

1. Ensure Python 3.9+ and Node.js are installed
2. Run `.\start-servers.ps1` from repository root
3. Backend starts on `http://localhost:8080`
4. Frontend starts on `http://localhost:5173`
5. Share the local IP address URL with players on the same network

### Game Documentation

- [GAME_RULES.md](GAME_RULES.md) - Implemented game rules (authoritative for current version)
- [README.md](README.md) - Original party game research (broader scope, variant analysis)
- [RECONNECTION.md](RECONNECTION.md) - Reconnection system architecture and testing

### Development Workflow

When adding new features:
1. Review [constitution](.specify/memory/constitution.md) for alignment with project principles
2. Use `speckit.specify` to document feature requirements
3. Create implementation plan with `speckit.plan`
4. Break into tasks using `speckit.tasks`
5. Implement following the constitution guidelines (simple, mobile-first, local-only)
6. Test manually on phones connected to the same network

## Key Game Mechanics

### Implemented in MVP (v001-core-game-mvp)

**Word Distribution:**
- Classic variant only: All non-impostors get the same word, impostor sees "You are the IMPOSTOR!"
- First-turn impostor advantage: If impostor goes first, they receive a helper clue
- Word categories: Food and Animals with 10 words each plus helper clues

**Clue Rules:**
- Multi-word clues allowed (entire input accepted as-is)
- Non-impostors CANNOT use the secret word or word fragments in their clues
- Players CANNOT reuse words from previous clues (strict word-level validation)
- Impostor CAN use the secret word (obvious tell, allowed for strategic bluffing)
- First-turn impostor cannot reuse their helper clue

**Win Conditions:**
- Non-impostors win if they vote out the impostor (majority rules)
- Impostor wins on tie votes (no elimination)
- Impostor wins if not correctly identified

**Reconnection & Persistence:**
- Device-based reconnection via UUID in localStorage
- 30-second timeout for disconnected players
- Host disconnect ends game if not rejoined within 30 seconds
- Full state restoration: word, impostor status, clues, votes preserved
- SQLite database persistence for all game state

### Future Variants (Not Yet Implemented)

See [README.md](README.md) for research on additional variants:
- Similar-word variant (impostor gets related word)
- Multiple impostors (2+ impostors)
- Single-word-only clue mode
- Different win conditions and edge cases
