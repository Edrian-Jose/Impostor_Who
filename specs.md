# Impostor Who - Specification Prompts

This file contains prompts for the speckit workflow to build the "Impostor Who?" party game.

---

## 1. Constitution Prompt

Use with: `/speckit.constitution`

```
Create a constitution for "Impostor Who?" - a local network party game.

PROJECT NAME: Impostor Who

PRINCIPLES (5 total):

1. Local-First Simplicity
   - Game runs entirely on local network (LAN/intranet)
   - No external dependencies, cloud services, or internet required
   - Players connect via host's private IP (192.168.x.x or 10.x.x.x)
   - SQLite or in-memory database for session data

2. Clean Minimal Codebase
   - No tests required - rapid prototyping focus
   - Simple, readable code over clever abstractions
   - Minimal dependencies - only what's necessary
   - Single responsibility: each file does one thing well

3. Mobile-First Responsive Design
   - All interfaces must work on phones (320px+) and laptops
   - Touch-friendly controls (large tap targets, swipe gestures)
   - Vue.js SPA with Vuetify or PrimeVue components
   - Tailwind CSS for utility styling

4. Real-Time Multiplayer
   - WebSocket for instant game state updates
   - Python backend (FastAPI) for game logic and state management
   - Players identified by name + device IP
   - Host controls game flow (start, next phase, end)

5. Fun Over Features
   - Core gameplay loop must be polished before adding variants
   - UI feedback for all actions (who gave clues, vote counts, reveals)
   - Playable and enjoyable with 3-8 players
   - Quick rounds (under 5 minutes per game)

GOVERNANCE:
- Constitution amendments require updating this document
- Features must align with Local-First and Fun Over Features principles
- Version: 1.0.0 | Ratified: 2025-02-05
```

---

## 2. Specification Prompts (Incremental)

### Spec 1: Core Playable Game (MVP)

Use with: `/speckit.specify`

```
Feature: Core Playable Game (MVP)

Create the minimum viable "Impostor Who?" game that I can play with friends tonight on my local network.

TECH STACK:
- Frontend: Vue.js 3 (Composition API), Vuetify 3 or PrimeVue, Tailwind CSS
- Backend: Python FastAPI with WebSocket support
- Database: SQLite (or in-memory dict for simplicity)
- No authentication - just name entry

CORE FLOW:

1. HOST CREATES GAME
   - Host opens app at localhost:8000
   - Sees "Create Game" button
   - Enters their name
   - Gets a game code (4 letters, e.g., "ABCD")
   - Sees lobby with their name and shareable URL (http://192.168.x.x:8000/join/ABCD)

2. PLAYERS JOIN
   - Players go to host's IP:8000
   - Enter game code + their name
   - Appear in host's lobby in real-time
   - Player's IP recorded for identification

3. HOST STARTS GAME
   - Host sees all players (3-8), clicks "Start Game"
   - Backend randomly selects 1 impostor
   - Backend picks a random word from a hardcoded category (Food: pizza, burger, sushi, etc.)
   - Each player's screen shows:
     - Non-impostors: "Your word is: PIZZA"
     - Impostor: "You are the IMPOSTOR!"

4. CLUE ROUND
   - Turn order displayed (randomized)
   - Current player highlighted
   - Player types ONE WORD clue and submits
   - All players see: "[PlayerName]: [clue]" in real-time
   - Auto-advance to next player
   - After all players give clues → move to voting

5. VOTING PHASE
   - All players see list of all players
   - Each player taps to vote for suspected impostor
   - Cannot vote for self
   - Votes hidden until all submitted
   - Host can force-end voting after 60 seconds

6. REVEAL
   - Show vote results (who got how many votes)
   - Reveal who was the impostor
   - Show the secret word
   - Display winner: "Impostor caught!" or "Impostor wins!"
   - "Play Again" button returns to lobby

UI REQUIREMENTS:
- Large readable text (mobile-first)
- Clear visual states: waiting, your turn, voting, reveal
- Player list always visible
- Smooth transitions between phases

WORD LIST (hardcoded for MVP):
Food: pizza, burger, sushi, pasta, taco, salad, steak, soup, sandwich, noodles
Animals: dog, cat, elephant, tiger, penguin, dolphin, eagle, snake, rabbit, bear
```

---

### Spec 2: Enhanced Game Experience

Use with: `/speckit.specify`

```
Feature: Enhanced Game Experience

Build on the MVP to add polish and configurable options.

ENHANCEMENTS:

1. GAME SETTINGS (Host configurable before start)
   - Category selection: Food, Animals, Movies, Objects, Sports, Custom
   - Number of clue rounds: 1, 2, or 3
   - Clue time limit: Off, 10s, 15s, 30s
   - Vote time limit: 30s, 60s, 90s, unlimited

2. CLUE TIMER
   - Visual countdown during player's turn
   - Auto-skip if time runs out (clue shows as "...")
   - Audio/vibration warning at 5 seconds

3. IMPROVED VOTING UI
   - Show who has voted (checkmark) without showing their vote
   - Live vote count "4/6 players voted"
   - Animated reveal of votes

4. ROUND HISTORY
   - Show all clues given during voting phase
   - Players can scroll back to review clues
   - Clues stay visible during discussion

5. SCORING SYSTEM (Optional toggle)
   - Non-impostors: +1 for correct vote
   - Impostor: +2 for surviving, +1 for each wrong vote received
   - Running score across multiple games
   - Leaderboard in lobby

6. BETTER LOBBY
   - Show player avatars (colored initials)
   - Player ready status
   - Host can kick players
   - Chat/emoji reactions in lobby

7. EXPANDED WORD LISTS
   - 50+ words per category
   - Movies: inception, avatar, titanic, jaws, etc.
   - Objects: chair, phone, umbrella, clock, etc.
   - Sports: soccer, tennis, swimming, basketball, etc.
```

---

### Spec 3: Game Variants

Use with: `/speckit.specify`

```
Feature: Game Variants

Add the popular variants from the README for variety.

VARIANTS:

1. SIMILAR-WORD MODE
   - Impostor gets a RELATED word instead of blank
   - Example: Real word "pizza", Impostor gets "pie"
   - Makes bluffing easier but detectable
   - Requires curated word pairs in database
   - Reveal shows both words

2. MULTIPLE IMPOSTORS
   - Host setting: 1, 2, or "Auto" (scales with player count)
   - Auto: 1 impostor (3-5 players), 2 impostors (6-8 players)
   - Impostors don't know each other (chaos mode)
   - Win condition: All impostors must be caught OR any impostor survives

3. IMPOSTOR GUESS MECHANIC
   - Impostor can attempt to guess the word once
   - Button appears during clue round or voting
   - Correct guess = Impostor instant win
   - Wrong guess = Impostor revealed, non-impostors win
   - Optional: Allow/disable this per game

4. SUDDEN DEATH VOTE
   - Any player can call "Emergency Vote" mid-round
   - Requires 2+ players to second the motion
   - If passed, immediate voting phase
   - If impostor survives emergency vote, impostor wins

5. TIE HANDLING OPTIONS
   - Setting: "No elimination" (another clue round)
   - Setting: "Runoff vote" (tied players only)
   - Setting: "Random elimination" (coin flip)
```

---

### Spec 4: Polish and Quality of Life

Use with: `/speckit.specify`

```
Feature: Polish and Quality of Life

Final polish for a delightful user experience.

POLISH:

1. ANIMATIONS
   - Card flip for word reveal
   - Confetti for winners
   - Shake animation for impostor reveal
   - Smooth transitions between phases
   - Loading spinners for async actions

2. SOUND EFFECTS (optional, toggleable)
   - Join game chime
   - Your turn notification
   - Timer ticking (last 5 seconds)
   - Vote submitted
   - Reveal dramatic sound

3. ACCESSIBILITY
   - High contrast mode
   - Larger text option
   - Screen reader friendly labels
   - Keyboard navigation support

4. CONNECTION HANDLING
   - Reconnect automatically if connection drops
   - Show "Player disconnected" status
   - Host can remove disconnected players
   - Game pauses if active player disconnects

5. GAME HISTORY
   - View past games in lobby
   - Statistics: games played, win rate, favorite words
   - "Rematch" button with same players

6. DARK MODE
   - System preference detection
   - Manual toggle in settings
   - Persistent preference

7. PWA SUPPORT
   - Installable on mobile home screen
   - Offline lobby (shows last game info)
   - Push notifications for turn (if supported)
```

---

## 3. Plan Prompts

### Plan 1: MVP Implementation

Use with: `/speckit.plan`

```
Create an implementation plan for Spec 1: Core Playable Game (MVP)

Focus on getting a working game as fast as possible.

CONSTRAINTS:
- No tests
- Simple code over perfect architecture
- Hardcoded word list is fine
- In-memory game state (no persistence needed for MVP)

EXPECTED STRUCTURE:
backend/
  main.py          # FastAPI app, routes, WebSocket
  game.py          # Game logic (create, join, distribute words, voting)
  models.py        # Pydantic models for game state
  words.py         # Hardcoded word lists

frontend/
  src/
    App.vue        # Main app with router
    views/
      Home.vue     # Create/Join game
      Lobby.vue    # Waiting room
      Game.vue     # Main game (clues, voting, reveal)
    components/
      PlayerList.vue
      ClueInput.vue
      VotingPanel.vue
      RevealScreen.vue
    stores/
      game.js      # Pinia store for game state
    composables/
      useWebSocket.js  # WebSocket connection handling

Prioritize: Working game > Code quality > Features
```

---

### Plan 2: Full Implementation

Use with: `/speckit.plan`

```
Create an implementation plan for Specs 1-4 as a phased rollout.

PHASE 1 (Day 1): MVP Core
- Backend WebSocket server with game rooms
- Frontend join/lobby flow
- Basic clue and voting mechanics
- Word reveal

PHASE 2 (Day 2): Enhanced Experience
- Game settings UI
- Timers for clues and voting
- Improved voting with live status
- Scoring system

PHASE 3 (Day 3): Variants
- Similar-word mode with word pairs
- Multiple impostors support
- Impostor guess mechanic

PHASE 4 (Day 4): Polish
- Animations and transitions
- Sound effects
- Dark mode
- Connection resilience

Deliverable per phase: Playable increment that can be demoed
```

---

## Quick Start

1. Run `/speckit.constitution` with the constitution prompt above
2. Run `/speckit.specify` with Spec 1 (MVP) prompt
3. Run `/speckit.plan` with Plan 1 prompt
4. Run `/speckit.implement` to build

Start playing with friends after Phase 1!
