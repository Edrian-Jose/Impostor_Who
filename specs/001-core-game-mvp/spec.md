# Feature Specification: Core Playable Game (MVP)

**Feature Branch**: `001-core-game-mvp`
**Created**: 2026-02-06
**Updated**: 2026-02-06
**Status**: Production-Ready (Enhanced)
**Input**: User description: "Create the minimum viable Impostor Who? game playable with friends on local network"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Host Creates and Manages Game (Priority: P1)

As a host, I want to create a game session on my local network so that my friends can join and play Impostor Who together.

**Why this priority**: Without a host creating a game, no gameplay is possible. This is the foundation that enables all other features.

**Independent Test**: Can be fully tested by one person creating a game and seeing the lobby with shareable URL. Delivers value by proving the core infrastructure works.

**Acceptance Scenarios**:

1. **Given** I open the app in my browser, **When** I click "Create Game" and enter my name, **Then** I see a lobby screen with a 4-letter game code and a shareable URL containing my local IP address.

2. **Given** I am in the lobby as host, **When** players join, **Then** I see their names appear in real-time without refreshing.

3. **Given** I have 3-8 players in the lobby, **When** I click "Start Game", **Then** the game begins and all players transition to the word reveal screen.

4. **Given** I have fewer than 3 players, **When** I try to start the game, **Then** I see a message indicating more players are needed.

5. **Given** I have more than 8 players, **When** another player tries to join, **Then** they see a message that the game is full.

---

### User Story 2 - Player Joins Game (Priority: P2)

As a player, I want to join an existing game using a code so that I can participate in the Impostor Who game with my friends.

**Why this priority**: After the host creates a game, players must be able to join. This completes the lobby phase and enables multiplayer.

**Independent Test**: Can be tested by having a second device navigate to the host's IP, enter the game code and name, and verify they appear in the lobby.

**Acceptance Scenarios**:

1. **Given** I navigate to the host's IP address in my browser, **When** I enter a valid 4-letter game code and my name, **Then** I join the lobby and see other players who have already joined.

2. **Given** I enter an invalid game code, **When** I submit, **Then** I see an error message indicating the game was not found.

3. **Given** I enter a name already taken in this game, **When** I submit, **Then** I see an error message asking me to choose a different name.

4. **Given** I have joined a game, **When** the host starts the game, **Then** my screen automatically transitions to show either my secret word or that I am the impostor.

---

### User Story 3 - Play Complete Game Round (Priority: P3)

As a player, I want to give clues, vote for the impostor, and see the results so that I can enjoy the full game experience.

**Why this priority**: This is the core gameplay loop. Without it, there is no actual game—just a lobby.

**Independent Test**: Can be tested with 3+ players completing one full round: clue-giving, voting, and reveal phases.

**Acceptance Scenarios**:

1. **Given** the game has started and I am NOT the impostor, **When** I view my screen, **Then** I see the secret word clearly displayed (e.g., "Your word is: PIZZA").

2. **Given** the game has started and I AM the impostor, **When** I view my screen, **Then** I see a clear indication that I am the impostor (e.g., "You are the IMPOSTOR!") with no secret word.

3. **Given** the game has started and I AM the impostor and I am first in turn order, **When** I view my screen during my turn, **Then** I see a helper clue related to the secret word to assist me in giving a believable clue.

4. **Given** it is my turn in the clue round, **When** I type a clue and submit, **Then** all players see my clue appear in real-time and the turn advances to the next player.

5. **Given** it is NOT my turn, **When** I try to submit a clue, **Then** I cannot submit (input is disabled or hidden).

6. **Given** I am NOT the impostor, **When** I try to submit a clue containing the secret word, **Then** I see an error message preventing submission.

7. **Given** I try to submit a clue that duplicates or contains words from previous clues, **When** I submit, **Then** I see an error message indicating which word conflicts.

8. **Given** all players have given clues, **When** the clue round ends, **Then** all players automatically transition to the voting phase.

9. **Given** I am in the voting phase, **When** I tap on another player's name, **Then** my vote is registered and I see confirmation that I have voted.

10. **Given** I am in the voting phase, **When** I try to vote for myself, **Then** my own name is not selectable.

11. **Given** all players have voted OR the host force-ends voting after 60 seconds, **When** voting ends, **Then** all players see the reveal screen.

12. **Given** I am on the reveal screen, **When** results are shown, **Then** I see: vote tallies per player, who the impostor was, the secret word, and whether the impostor was caught or won.

13. **Given** I am on the reveal screen, **When** I click "Play Again", **Then** all players return to the lobby with the same players ready for another round.

---

### User Story 4 - Reconnection and Persistence (Priority: P4)

As a player, I want to rejoin a game if I disconnect so that temporary network issues or accidental browser closes don't ruin the game for everyone.

**Why this priority**: Enhances reliability and user experience by allowing recovery from common disruptions.

**Independent Test**: Can be tested by disconnecting a player mid-game and verifying they can rejoin with full state restored.

**Acceptance Scenarios**:

1. **Given** I am in a game and close my browser, **When** I reopen the site, **Then** I see a "Rejoin Game?" dialog with my previous game code and player name.

2. **Given** I see the rejoin dialog, **When** I click "Rejoin", **Then** I am reconnected to the game with my word/impostor status, clues, and votes preserved.

3. **Given** I disconnect during the game, **When** I am offline for less than 30 seconds, **Then** other players see me as "disconnected" but my slot is preserved.

4. **Given** I disconnect during the game, **When** I am offline for more than 30 seconds, **Then** I am permanently removed from the game and other players are notified.

5. **Given** I disconnect when it's my turn to give a clue, **When** I am offline for more than 30 seconds, **Then** my turn is automatically skipped and the next player's turn begins.

6. **Given** I am the host and disconnect, **When** I am offline for less than 30 seconds, **Then** players see a warning that I have 30 seconds to rejoin.

7. **Given** I am the host and disconnect, **When** I am offline for more than 30 seconds, **Then** the game ends for all players.

8. **Given** multiple players disconnect, **When** fewer than 3 players remain connected, **Then** the game ends automatically.

---

### Edge Cases

- **Player disconnection (< 30s)**: Player marked as "offline" (grayed out), slot preserved, can rejoin anytime with full state restored
- **Player disconnection (> 30s)**: Player permanently removed from game, other players notified
- **Disconnection during player's turn**: Game waits 30 seconds, then auto-skips turn with "(disconnected)" clue
- **Host disconnection (< 30s)**: Players see warning message, host can rejoin, game continues
- **Host disconnection (> 30s)**: Game ends for all players after timeout
- **Insufficient players**: If < 3 connected players remain after disconnections, game ends automatically
- **Reconnection mid-game**: Player reconnects via device ID, sees full game state (word, impostor status, all clues, vote status)
- **Tie votes**: If multiple players tie for most votes, the impostor wins (no elimination occurs)
- **Impostor correctly identified**: Standard majority rules apply—if the impostor gets the most votes, non-impostors win
- **Empty clue submission**: Players cannot submit an empty clue; the submit button remains disabled until text is entered
- **Multi-word clues**: Players may enter single or multiple words as clues; all input is accepted as-is
- **Duplicate clues**: Players cannot reuse words from previous clues; system validates word-level and substring overlaps
- **Secret word in clue**: Non-impostors cannot use the secret word or its parts in their clues; impostor CAN (obvious tell)
- **Helper clue reuse**: First-turn impostor cannot reuse their helper clue or its parts in their own clue
- **First-turn impostor advantage**: If impostor is randomly first in turn order, they receive a one-time helper clue for balance

## Requirements *(mandatory)*

### Functional Requirements

**Game Setup**
- **FR-001**: System MUST allow a host to create a new game session by entering their name
- **FR-002**: System MUST generate a unique 4-letter alphabetic game code for each session
- **FR-003**: System MUST display a shareable URL using the host's local network IP address
- **FR-004**: System MUST support 3-8 players per game session

**Player Management**
- **FR-005**: System MUST allow players to join using a game code and their name
- **FR-006**: System MUST prevent duplicate player names within a single game
- **FR-007**: System MUST identify players by their name and device IP address
- **FR-008**: System MUST update all connected players in real-time when players join or leave

**Game Start**
- **FR-009**: System MUST allow only the host to start the game
- **FR-010**: System MUST randomly select exactly one impostor when the game starts
- **FR-011**: System MUST randomly select a secret word from a hardcoded category
- **FR-012**: System MUST display the secret word to all non-impostors
- **FR-013**: System MUST display "You are the IMPOSTOR!" to the selected impostor

**Clue Round**
- **FR-014**: System MUST establish a randomized turn order at game start
- **FR-015**: System MUST highlight the current player whose turn it is
- **FR-016**: System MUST accept text input as a clue per turn (single or multiple words allowed)
- **FR-017**: System MUST broadcast each submitted clue to all players in real-time
- **FR-018**: System MUST automatically advance to the next player after clue submission
- **FR-019**: System MUST transition to voting phase after all players have given clues

**Voting Phase**
- **FR-020**: System MUST display all players as voting options
- **FR-021**: System MUST prevent players from voting for themselves
- **FR-022**: System MUST keep votes hidden until all players have voted or timeout
- **FR-023**: System MUST allow the host to force-end voting after 60 seconds
- **FR-024**: System MUST transition to reveal phase when voting ends

**Reveal Phase**
- **FR-025**: System MUST display vote counts for each player
- **FR-026**: System MUST reveal who the impostor was
- **FR-027**: System MUST reveal the secret word
- **FR-028**: System MUST display the game outcome (impostor caught or impostor wins)
- **FR-029**: System MUST provide a "Play Again" option that returns all players to lobby

**Word Lists**
- **FR-030**: System MUST include at least two word categories (Food, Animals)
- **FR-031**: Food category MUST include: pizza, burger, sushi, pasta, taco, salad, steak, soup, sandwich, noodles
- **FR-032**: Animals category MUST include: dog, cat, elephant, tiger, penguin, dolphin, eagle, snake, rabbit, bear
- **FR-033**: Each word MUST have associated helper clues for first-turn impostor assistance

**Reconnection & Persistence**
- **FR-034**: System MUST assign each device a unique identifier stored in browser storage
- **FR-035**: System MUST persist all game state to database in real-time
- **FR-036**: System MUST allow players to rejoin via device ID at any game phase
- **FR-037**: System MUST restore full game state on reconnection (word, impostor status, clues, votes, results)
- **FR-038**: System MUST display reconnection dialog when returning to site with active session
- **FR-039**: System MUST mark disconnected players as "offline" without removing them for 30 seconds
- **FR-040**: System MUST permanently remove players disconnected for more than 30 seconds
- **FR-041**: System MUST automatically skip turns of disconnected players after 30 second timeout
- **FR-042**: System MUST end game if fewer than 3 connected players remain
- **FR-043**: System MUST allow host to reconnect within 30 seconds
- **FR-044**: System MUST end game if host fails to reconnect within 30 seconds

**Helper Clues**
- **FR-045**: System MUST detect if impostor is first in randomized turn order
- **FR-046**: System MUST provide a helper clue to first-turn impostor from predefined list
- **FR-047**: System MUST show helper clue only to impostor and only during their turn
- **FR-048**: System MUST hide helper clue after impostor's first turn ends

**Clue Validation**
- **FR-049**: System MUST prevent non-impostors from using the secret word in their clues
- **FR-050**: System MUST prevent non-impostors from using words containing or contained by the secret word
- **FR-051**: System MUST allow impostors to use the secret word in their clues
- **FR-052**: System MUST prevent players from submitting exact duplicate clues
- **FR-053**: System MUST prevent players from using words that appeared in previous clues
- **FR-054**: System MUST prevent players from using words that overlap with previous clue words
- **FR-055**: System MUST prevent impostor from using their helper clue in their own clue submission
- **FR-056**: System MUST display specific error messages indicating which word or rule was violated

### Key Entities

- **Game Session**: Represents an active game; has a unique code, list of players, current phase, secret word, impostor assignment, helper clue (if applicable), and disconnection tracking
- **Player**: A participant in the game; identified by name, IP, and device ID; has a role (host/player), impostor status, and connection status
- **Device**: A unique identifier (UUID) stored in browser localStorage for reconnection purposes
- **Clue**: A text hint given by a player during their turn; associated with the player who gave it; validated for uniqueness
- **Vote**: A player's selection of who they believe is the impostor; hidden until reveal
- **Word Category**: A collection of words with associated helper clues for first-turn impostor assistance
- **Disconnection Timer**: Tracks when players disconnect; triggers removal after 30 seconds

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A complete game round (create, join, play, reveal) can be completed in under 5 minutes with 4 players
- **SC-002**: Players can join a game within 30 seconds of receiving the game code and URL
- **SC-003**: All game state updates (player joins, clues, votes) appear on all connected devices within 1 second
- **SC-004**: The game is playable on mobile devices with screen widths as small as 320px
- **SC-005**: All interactive elements (buttons, vote targets) are easily tappable on mobile (minimum 44px touch targets)
- **SC-006**: First-time players can understand how to play without external instructions
- **SC-007**: The game supports at least 8 simultaneous players without noticeable lag
- **SC-008**: Host can create a game and see the shareable URL within 5 seconds
- **SC-009**: 90% of users can successfully complete their first game without confusion or errors
- **SC-010**: Disconnected players can rejoin within 30 seconds without losing progress
- **SC-011**: Players receive clear error messages when submitting invalid clues (duplicates or secret word)
- **SC-012**: First-turn impostor can give a believable clue using the helper clue within 30 seconds
- **SC-013**: Game automatically recovers when players disconnect and reconnect during any phase

## Clarifications

### Session 2026-02-06 (Initial)

- Q: How should multi-word clue submissions be handled? → A: Accept entire input as-is (allow multi-word clues)
- Q: How should tie votes be resolved? → A: Impostor wins on any tie (no elimination)

### Session 2026-02-06 (Post-Implementation Enhancements)

- Q: How should reconnection work? → A: Device-based UUID with full state restoration and 30s grace period
- Q: Should first-turn impostor get help? → A: Yes, provide helper clue from predefined list
- Q: How strict should clue validation be? → A: Prevent duplicates, word overlaps, and secret word usage (non-impostors)
- Q: What happens to disconnected players? → A: 30s timeout, then permanent removal; game ends if < 3 players

## Assumptions

- Players are on the same local network (LAN) as the host
- Players have modern web browsers (Chrome, Safari, Firefox, Edge from 2020+)
- No persistent accounts or authentication required—device ID used for reconnection only
- Sessions are persisted to SQLite database for reconnection support
- One clue round per game (all players give one clue each before voting)
- Simple majority determines the vote winner; ties favor the impostor (impostor wins)
- Word category is randomly selected by the system (not chosen by host) for MVP
- Disconnection timeout is 30 seconds (not configurable)
- Background cleanup runs every 5 seconds
- Helper clues are predefined (5 per word, randomly selected if impostor is first)
