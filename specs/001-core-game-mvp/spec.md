# Feature Specification: Core Playable Game (MVP)

**Feature Branch**: `001-core-game-mvp`
**Created**: 2026-02-06
**Status**: Draft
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

3. **Given** it is my turn in the clue round, **When** I type a clue and submit, **Then** all players see my clue appear in real-time and the turn advances to the next player.

4. **Given** it is NOT my turn, **When** I try to submit a clue, **Then** I cannot submit (input is disabled or hidden).

5. **Given** all players have given clues, **When** the clue round ends, **Then** all players automatically transition to the voting phase.

6. **Given** I am in the voting phase, **When** I tap on another player's name, **Then** my vote is registered and I see confirmation that I have voted.

7. **Given** I am in the voting phase, **When** I try to vote for myself, **Then** my own name is not selectable.

8. **Given** all players have voted OR the host force-ends voting after 60 seconds, **When** voting ends, **Then** all players see the reveal screen.

9. **Given** I am on the reveal screen, **When** results are shown, **Then** I see: vote tallies per player, who the impostor was, the secret word, and whether the impostor was caught or won.

10. **Given** I am on the reveal screen, **When** I click "Play Again", **Then** all players return to the lobby with the same players ready for another round.

---

### Edge Cases

- **Disconnection during game**: If a player disconnects mid-game, their turn is skipped and they cannot vote. The game continues with remaining players.
- **Host disconnection**: If the host disconnects, the game ends for all players with a message indicating the host left.
- **Tie votes**: If multiple players tie for most votes, the impostor wins (no elimination occurs).
- **Impostor correctly identified**: Standard majority rules apply—if the impostor gets the most votes, non-impostors win.
- **Empty clue submission**: Players cannot submit an empty clue; the submit button remains disabled until text is entered.
- **Multi-word clues**: Players may enter single or multiple words as clues; all input is accepted as-is.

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

### Key Entities

- **Game Session**: Represents an active game; has a unique code, list of players, current phase, secret word, and impostor assignment
- **Player**: A participant in the game; identified by name and IP; has a role (host/player) and impostor status
- **Clue**: A text hint given by a player during their turn; associated with the player who gave it
- **Vote**: A player's selection of who they believe is the impostor; hidden until reveal
- **Word Category**: A collection of words from which the secret word is randomly selected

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

## Clarifications

### Session 2026-02-06

- Q: How should multi-word clue submissions be handled? → A: Accept entire input as-is (allow multi-word clues)
- Q: How should tie votes be resolved? → A: Impostor wins on any tie (no elimination)

## Assumptions

- Players are on the same local network (LAN) as the host
- Players have modern web browsers (Chrome, Safari, Firefox, Edge from 2020+)
- No persistent accounts or authentication required—sessions are ephemeral
- One clue round per game (all players give one clue each before voting)
- Simple majority determines the vote winner; ties favor the impostor (impostor wins)
- Word category is randomly selected by the system (not chosen by host) for MVP
