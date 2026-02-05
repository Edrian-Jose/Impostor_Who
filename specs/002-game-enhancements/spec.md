# Feature Specification: Enhanced Game Experience

**Feature Branch**: `002-game-enhancements`
**Created**: 2026-02-06
**Status**: Draft
**Input**: User description: "Feature: Enhanced Game Experience - Build on the MVP (spec 001) to add polish and configurable options"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Host Configures Game Settings (Priority: P1)

As a host, I want to customize game parameters before starting so that I can tailor the experience to my group's preferences and time constraints.

**Why this priority**: Enables all other enhancements by providing the configuration layer. Without this, features like timers, multiple rounds, and category selection cannot be used effectively.

**Independent Test**: Can be fully tested by host creating a game, accessing settings panel, modifying all available options, and verifying they persist when starting the game. Delivers value by proving configuration system works.

**Acceptance Scenarios**:

1. **Given** I am in the lobby as host, **When** I click "Game Settings", **Then** I see a settings panel with all configurable options (category, clue rounds, clue timer, vote timer).

2. **Given** I am viewing game settings, **When** I select a word category (Food, Animals, Movies, Objects, Sports, or Custom), **Then** the selection is highlighted and saved.

3. **Given** I am viewing game settings, **When** I select number of clue rounds (1, 2, or 3), **Then** the selection is saved and will apply when game starts.

4. **Given** I am viewing game settings, **When** I select clue time limit (Off, 10s, 15s, or 30s), **Then** the selection is saved.

5. **Given** I am viewing game settings, **When** I select vote time limit (30s, 60s, 90s, or unlimited), **Then** the selection is saved.

6. **Given** I have configured custom settings, **When** I start the game, **Then** all players see the game using those configured settings.

7. **Given** I select "Custom" category, **When** the settings panel opens, **Then** I see a text area where I can enter custom words (one per line).

8. **Given** I am a non-host player, **When** I view the lobby, **Then** I cannot access or modify game settings.

---

### User Story 2 - Players Use Clue Timer (Priority: P2)

As a player, I want to see a countdown timer during my turn so that I stay aware of time limits and the game maintains good pacing.

**Why this priority**: Directly improves core gameplay experience by adding urgency and maintaining game flow. Prevents slow players from stalling the game.

**Independent Test**: Can be tested by configuring a clue timer, starting a game, and verifying the timer counts down during each player's turn with proper auto-skip behavior.

**Acceptance Scenarios**:

1. **Given** the host has set a clue time limit (10s, 15s, or 30s), **When** it becomes my turn to give a clue, **Then** I see a visual countdown timer showing remaining seconds.

2. **Given** the countdown timer is running, **When** time reaches 5 seconds remaining, **Then** I receive an audio beep or device vibration warning.

3. **Given** the countdown timer is running, **When** I submit my clue before time expires, **Then** the timer stops and my clue is accepted normally.

4. **Given** the countdown timer reaches 0, **When** time expires, **Then** my turn is automatically skipped, other players see "..." as my clue, and the next player's turn begins.

5. **Given** the host has set clue timer to "Off", **When** it becomes my turn, **Then** I do not see any countdown timer and can take unlimited time.

6. **Given** I am not the current player, **When** another player's timer is counting down, **Then** I see their timer in real-time.

---

### User Story 3 - Enhanced Voting Experience (Priority: P2)

As a player, I want to see who has voted and experience an animated reveal so that voting feels more engaging and I can track discussion readiness.

**Why this priority**: Improves the social deduction experience by adding transparency and excitement. Makes the voting phase more dynamic.

**Independent Test**: Can be tested with 3+ players voting and verifying checkmarks appear, vote count updates, and reveal animation plays correctly.

**Acceptance Scenarios**:

1. **Given** I am in the voting phase, **When** I cast my vote, **Then** other players see a checkmark next to my name without knowing who I voted for.

2. **Given** multiple players are voting, **When** votes are cast, **Then** I see a live counter showing "X/Y players voted" (e.g., "4/6 players voted").

3. **Given** all players have voted OR the vote timer expires, **When** voting ends, **Then** I see an animated reveal of vote results (e.g., votes appear one-by-one or bars fill up).

4. **Given** the reveal animation is playing, **When** each vote is revealed, **Then** I see which player received each vote with visual emphasis.

5. **Given** I have already voted, **When** waiting for others, **Then** I can see the checkmarks and vote count update in real-time as others vote.

---

### User Story 4 - Review Clue History (Priority: P2)

As a player, I want to scroll through all previously given clues during the voting phase so that I can make an informed decision about who the impostor is.

**Why this priority**: Critical for gameplay strategy. Without visible clue history, players must rely on memory alone, reducing the game's strategic depth.

**Independent Test**: Can be tested by playing through clue rounds, entering voting phase, and verifying all clues remain visible and scrollable.

**Acceptance Scenarios**:

1. **Given** I am in the voting phase, **When** I view my screen, **Then** I see all clues given during all previous rounds in chronological order.

2. **Given** there are many clues (multiple rounds), **When** the clue list exceeds screen height, **Then** I can scroll up and down to review all clues.

3. **Given** I am reviewing clue history, **When** I look at each clue, **Then** I see the player's name and their clue text clearly labeled (e.g., "Alice: fluffy and cute").

4. **Given** I am in a multi-round game (2 or 3 clue rounds), **When** viewing clue history, **Then** I can distinguish which round each clue was given (e.g., "Round 1", "Round 2" headers).

5. **Given** clues are displayed during voting, **When** I am discussing with other players, **Then** the clue history remains visible and does not disappear.

---

### User Story 5 - Track Scores Across Games (Priority: P3)

As a player, I want to earn points for correct votes and see a leaderboard so that I feel motivated to play multiple rounds and compete with friends.

**Why this priority**: Adds replay value and competitive element. Optional feature that enhances social experience without being core to basic gameplay.

**Independent Test**: Can be tested by enabling scoring, playing multiple games with the same players, and verifying scores accumulate and leaderboard updates correctly.

**Acceptance Scenarios**:

1. **Given** I am the host creating a game, **When** I view game settings, **Then** I see a toggle option "Enable Scoring" that defaults to OFF.

2. **Given** scoring is enabled and I am a non-impostor, **When** I vote for the impostor and they are eliminated, **Then** I earn +1 point added to my total score.

3. **Given** scoring is enabled and I am the impostor, **When** I survive the voting phase, **Then** I earn +2 points for surviving.

4. **Given** scoring is enabled and I am the impostor, **When** non-impostors vote for me, **Then** I earn +1 point for each player who voted for me (incorrect votes).

5. **Given** scoring is enabled and a game ends, **When** I view the reveal screen, **Then** I see updated scores for all players showing points earned this round and cumulative totals.

6. **Given** I return to the lobby after a scored game, **When** I view the lobby, **Then** I see a leaderboard showing all players ranked by total score.

7. **Given** scoring is disabled, **When** I play games, **Then** I do not see any score displays or leaderboard.

8. **Given** scoring is enabled and a new player joins the lobby, **When** they join, **Then** they start with 0 points while existing players retain their scores.

---

### User Story 6 - Enhanced Lobby Experience (Priority: P3)

As a player, I want to see visual avatars, ready status, and communicate in the lobby so that waiting for the game to start feels more interactive and fun.

**Why this priority**: Improves pre-game social experience. Makes lobby feel polished and reduces perceived wait time through engagement.

**Independent Test**: Can be tested by multiple players joining lobby and using all lobby features (avatars, ready status, chat, kick functionality).

**Acceptance Scenarios**:

1. **Given** I join a game, **When** I view the lobby, **Then** I see each player represented by a colored circle with their initials (first two letters of name).

2. **Given** I am in the lobby, **When** I click a "Ready" button, **Then** other players see a checkmark or "Ready" indicator next to my avatar.

3. **Given** I am in the lobby, **When** I click the "Ready" button again, **Then** my ready status is toggled off and others see the indicator disappear.

4. **Given** I am the host, **When** I click on a non-host player in the lobby, **Then** I see a "Kick" option that removes them from the game when confirmed.

5. **Given** I am kicked by the host, **When** I am removed, **Then** I see a message "You were removed from the game" and return to the home screen.

6. **Given** I am in the lobby, **When** I click an emoji button, **Then** I can select from a set of emoji reactions (thumbs up, laugh, heart, thinking, etc.).

7. **Given** I send an emoji reaction, **When** it is sent, **Then** all players see my emoji appear near my avatar for 3 seconds before fading out.

8. **Given** multiple players send emojis rapidly, **When** reactions appear, **Then** they stack or queue visually without overlapping unreadably.

9. **Given** I am in the lobby, **When** I type a message in a chat input and press send, **Then** all players see my message in a scrollable chat feed.

10. **Given** there are many chat messages, **When** new messages arrive, **Then** the chat auto-scrolls to show the latest message.

---

### User Story 7 - More Word Variety (Priority: P4)

As a player, I want access to more word categories with larger word lists so that games feel fresh and I can choose themes my group enjoys.

**Why this priority**: Expands content but doesn't change core mechanics. Nice-to-have that increases replayability over many sessions.

**Independent Test**: Can be tested by selecting each new category and verifying random words are drawn from expanded lists.

**Acceptance Scenarios**:

1. **Given** I am the host configuring game settings, **When** I view category options, **Then** I see Food, Animals, Movies, Objects, and Sports as selectable categories.

2. **Given** I select "Movies" category, **When** the game starts, **Then** the secret word is randomly selected from at least 50 movie titles.

3. **Given** I select "Objects" category, **When** the game starts, **Then** the secret word is randomly selected from at least 50 common objects.

4. **Given** I select "Sports" category, **When** the game starts, **Then** the secret word is randomly selected from at least 50 sports-related words.

5. **Given** I select "Food" or "Animals" (existing categories), **When** the game starts, **Then** the secret word is randomly selected from an expanded list of at least 50 words (not just the original 10).

6. **Given** the impostor is first in turn order, **When** the game starts with a new category, **Then** the impostor receives a relevant helper clue for that category's word.

---

### Edge Cases

- **Clue timer expiration mid-typing**: If player is typing when timer expires, input is cleared and turn is skipped with "..." clue
- **Vote timer expiration with no votes**: If timer expires and some players haven't voted, voting ends with only submitted votes counted
- **Animated reveal during disconnection**: If a player disconnects during vote reveal animation, animation continues for remaining players
- **Clue history in multi-round games**: Round headers clearly separate clues (Round 1, Round 2, Round 3) to avoid confusion
- **Scoring with player disconnection**: Disconnected players do not earn points; if impostor disconnects before reveal, no survival points awarded
- **Ready status when host starts game**: Ready status is cosmetic only; host can start game regardless of ready count
- **Kicking players during game**: Host can only kick players while in lobby, not during active gameplay
- **Chat spam prevention**: No rate limiting in MVP, but chat messages are limited to 200 characters per message
- **Custom word list validation**: If custom word list has fewer than 10 words, host sees error and cannot start game with custom category
- **Emoji reaction overlap**: If 4+ players send emojis simultaneously, reactions stack vertically near each avatar with fade-out
- **Leaderboard with tied scores**: Players with identical scores are sorted alphabetically by name
- **Score persistence**: Scores reset when players leave lobby and rejoin; scores persist only within continuous lobby sessions
- **Multiple rounds with different settings**: Settings can only be changed in lobby, not between rounds of play-again sessions
- **Helper clues for new categories**: Each new category (Movies, Objects, Sports) must include 5 helper clues per word for impostor support

## Requirements *(mandatory)*

### Functional Requirements

**Game Configuration**
- **FR-001**: System MUST provide a host-only settings panel accessible from the lobby
- **FR-002**: System MUST allow host to select word category from: Food, Animals, Movies, Objects, Sports, Custom
- **FR-003**: System MUST allow host to select number of clue rounds: 1, 2, or 3
- **FR-004**: System MUST allow host to select clue time limit: Off, 10s, 15s, or 30s
- **FR-005**: System MUST allow host to select vote time limit: 30s, 60s, 90s, or unlimited
- **FR-006**: System MUST persist all configured settings when game starts
- **FR-007**: System MUST provide a text area for custom word input when "Custom" category is selected
- **FR-008**: System MUST validate custom word list has at least 10 words before allowing game start
- **FR-009**: System MUST disable settings access for non-host players

**Clue Timer**
- **FR-010**: System MUST display a visual countdown timer when clue time limit is not "Off"
- **FR-011**: System MUST show timer to all players (current player and spectators)
- **FR-012**: System MUST emit audio beep or trigger device vibration at 5 seconds remaining
- **FR-013**: System MUST auto-skip player's turn when timer reaches 0, displaying "..." as their clue
- **FR-014**: System MUST stop timer immediately when player submits valid clue
- **FR-015**: System MUST hide timer when clue time limit is set to "Off"
- **FR-016**: System MUST synchronize timer across all connected clients in real-time

**Voting UI Enhancements**
- **FR-017**: System MUST display a checkmark indicator next to players who have cast their vote
- **FR-018**: System MUST hide individual vote choices until voting phase ends
- **FR-019**: System MUST display live vote counter showing "X/Y players voted" format
- **FR-020**: System MUST update vote counter in real-time as votes are submitted
- **FR-021**: System MUST trigger animated reveal sequence when voting ends
- **FR-022**: System MUST display vote results with visual emphasis (e.g., bars filling, votes appearing sequentially)

**Round History**
- **FR-023**: System MUST display all previously given clues during voting phase
- **FR-024**: System MUST show player name and clue text for each entry
- **FR-025**: System MUST make clue history scrollable when content exceeds screen height
- **FR-026**: System MUST keep clue history visible throughout entire voting and discussion phase
- **FR-027**: System MUST separate clues by round headers (Round 1, Round 2, Round 3) in multi-round games
- **FR-028**: System MUST display clues in chronological order (oldest to newest)

**Scoring System**
- **FR-029**: System MUST provide a host-configurable toggle to enable/disable scoring (default: OFF)
- **FR-030**: System MUST award +1 point to non-impostors who vote for the impostor when impostor is eliminated
- **FR-031**: System MUST award +2 points to impostor if they survive the voting phase
- **FR-032**: System MUST award +1 point to impostor for each incorrect vote they receive
- **FR-033**: System MUST display points earned per player on reveal screen when scoring is enabled
- **FR-034**: System MUST track cumulative scores across multiple games within same lobby session
- **FR-035**: System MUST display leaderboard in lobby showing all players ranked by total score
- **FR-036**: System MUST initialize new players joining lobby with 0 points
- **FR-037**: System MUST reset all scores when players leave and rejoin lobby
- **FR-038**: System MUST hide all scoring UI elements when scoring is disabled

**Lobby Enhancements**
- **FR-039**: System MUST display each player as a colored avatar with their initials (first two letters of name)
- **FR-040**: System MUST assign unique colors to each player for visual distinction
- **FR-041**: System MUST provide a "Ready" toggle button for all players in lobby
- **FR-042**: System MUST display ready status indicator (e.g., checkmark) next to ready players
- **FR-043**: System MUST allow host to kick any non-host player from the lobby
- **FR-044**: System MUST show confirmation dialog before kicking a player
- **FR-045**: System MUST notify kicked player with message and return them to home screen
- **FR-046**: System MUST provide emoji reaction selector with at least 6 emoji options
- **FR-047**: System MUST display emoji reactions near player avatars for 3 seconds before fading
- **FR-048**: System MUST handle multiple simultaneous emoji reactions by stacking vertically
- **FR-049**: System MUST provide a chat input and send button in lobby
- **FR-050**: System MUST broadcast chat messages to all players in real-time
- **FR-051**: System MUST display chat messages in a scrollable feed
- **FR-052**: System MUST auto-scroll chat to latest message when new messages arrive
- **FR-053**: System MUST limit chat messages to 200 characters maximum

**Expanded Word Lists**
- **FR-054**: System MUST expand Food category to at least 50 words
- **FR-055**: System MUST expand Animals category to at least 50 words
- **FR-056**: System MUST add Movies category with at least 50 movie titles
- **FR-057**: System MUST add Objects category with at least 50 common objects
- **FR-058**: System MUST add Sports category with at least 50 sports-related words
- **FR-059**: Movies category MUST include: inception, avatar, titanic, jaws, frozen, shrek, gladiator, rocky, alien, psycho (plus 40+ more)
- **FR-060**: Objects category MUST include: chair, phone, umbrella, clock, mirror, lamp, keyboard, bottle, scissors, wallet (plus 40+ more)
- **FR-061**: Sports category MUST include: soccer, tennis, swimming, basketball, hockey, golf, boxing, running, skiing, cycling (plus 40+ more)
- **FR-062**: System MUST provide 5 helper clues per word for all new categories (Movies, Objects, Sports)

**Multi-Round Gameplay**
- **FR-063**: System MUST support 1, 2, or 3 clue rounds as configured by host
- **FR-064**: System MUST maintain same secret word and impostor across all rounds in a game
- **FR-065**: System MUST enforce clue validation across all rounds (no reusing words from any previous round)
- **FR-066**: System MUST proceed to voting phase only after all configured rounds are completed
- **FR-067**: System MUST reset clue validation state when starting a new game (after "Play Again")

### Key Entities

- **GameSettings**: Configuration chosen by host; includes category, clue rounds, clue timer, vote timer, scoring enabled
- **WordCategory**: A collection of at least 50 words with associated helper clues; categories include Food, Animals, Movies, Objects, Sports, Custom
- **PlayerAvatar**: Visual representation of player; includes colored circle, initials, ready status indicator
- **ClueTimer**: Countdown timer displayed during clue phase; triggers auto-skip and warning events
- **VoteProgress**: Real-time voting status; tracks who has voted, vote count, and triggers reveal animation
- **ClueHistory**: Chronological record of all clues given; organized by round, displayed during voting phase
- **ScoreRecord**: Player's cumulative points across games; tracks points earned per game and total score
- **Leaderboard**: Ranked display of players by total score; visible in lobby when scoring is enabled
- **ChatMessage**: A text message sent in lobby; includes sender name, message content, timestamp
- **EmojiReaction**: A temporary visual emoji displayed near player avatar; includes emoji type and fade-out timer

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Host can access and configure all game settings (category, rounds, timers) within 30 seconds
- **SC-002**: Clue timer countdown is visible and synchronized across all players within 500ms accuracy
- **SC-003**: Auto-skip triggers within 1 second of timer expiration and all players see "..." clue immediately
- **SC-004**: Vote count updates appear on all devices within 1 second of a player casting their vote
- **SC-005**: Animated vote reveal sequence completes within 5 seconds and is smooth (no stuttering)
- **SC-006**: Players can scroll through clue history of 20+ clues without lag on mobile devices
- **SC-007**: Leaderboard updates within 1 second after game ends when scoring is enabled
- **SC-008**: Player avatars with initials and colors are visually distinct for up to 8 players
- **SC-009**: Emoji reactions appear within 1 second of being sent and fade out smoothly after 3 seconds
- **SC-010**: Chat messages appear on all devices within 1 second of being sent
- **SC-011**: Host can kick a player with 2 taps (kick button + confirm) and player is removed within 2 seconds
- **SC-012**: Games with 50+ word categories have no repeated words across 10+ consecutive games
- **SC-013**: Multi-round games (2-3 rounds) maintain clue validation across all rounds without errors
- **SC-014**: First-time users can configure game settings without external help or confusion
- **SC-015**: 90% of players successfully use clue timer, voting UI, and lobby features without errors

## Assumptions

- All MVP functionality from spec 001 (core-game-mvp) is fully implemented and working
- Players have modern browsers supporting Web Audio API (for timer beep) and Vibration API (for mobile haptic feedback)
- Custom word lists are manually validated by host (no profanity filter or auto-validation beyond word count)
- Score persistence only lasts during continuous lobby sessions (scores reset when players fully leave and rejoin)
- Ready status in lobby is cosmetic and does not block host from starting the game
- Host cannot change settings once a game has started (settings can only be modified in lobby)
- Multi-round games use same turn order across all rounds (turn order established at game start)
- Vote timer "unlimited" option means no automatic timeout (host can still force-end voting manually)
- Emoji reactions are fire-and-forget (no confirmation or delivery guarantee beyond WebSocket broadcast)
- Chat messages are not persisted to database (chat history lost when lobby ends)
- Helper clues for new categories are manually curated (no AI generation)
- Color assignment for avatars uses a predefined palette of 8+ distinct colors
- Audio beep and vibration warnings use browser APIs (may not work in all environments)
