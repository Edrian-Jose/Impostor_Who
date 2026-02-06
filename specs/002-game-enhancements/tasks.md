# Tasks: Enhanced Game Experience

**Input**: Design documents from `/specs/002-game-enhancements/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Manual testing only (per Constitution principle II - no automated tests required)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/` (Python/FastAPI)
- **Frontend**: `frontend/src/` (Vue.js 3)
- All paths are absolute from repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Document and prepare for feature implementation

- [X] T001 Review quickstart.md implementation roadmap
- [X] T002 [P] Review research.md technical decisions (audio, animations, timer sync, etc.)
- [X] T003 [P] Review data-model.md entity definitions and relationships
- [X] T004 [P] Review contracts/ WebSocket API specifications

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure extensions that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Backup existing backend/database.py before schema changes
- [X] T006 Backup existing frontend/src/stores/ before adding new stores
- [X] T007 [P] Create avatar colors utility in frontend/src/utils/colors.js with 10-color palette
- [X] T008 [P] Document multi-round game state transitions in backend/game.py comments

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Host Configures Game Settings (Priority: P1) 🎯 MVP

**Goal**: Enable host to configure game parameters (category, rounds, timers, scoring) before starting

**Independent Test**: Host can access settings panel, modify all options, save, and all players see updated settings

### Backend Implementation for User Story 1

- [X] T009 [P] [US1] Create GameSettings dataclass in backend/models.py with fields: category, custom_words, clue_rounds, clue_timer, vote_timer, scoring_enabled
- [X] T010 [P] [US1] Extend Game dataclass in backend/models.py with settings, current_round, total_rounds fields
- [X] T011 [US1] Update SQLite schema in backend/database.py to add settings JSON column to games table
- [X] T012 [US1] Implement database migration to add settings column with default values for existing games
- [X] T013 [US1] Add update_settings WebSocket handler in backend/main.py to process settings updates from host
- [X] T014 [US1] Implement host-only validation in update_settings handler (return UNAUTHORIZED error for non-host)
- [X] T015 [US1] Validate settings enums (category, clue_timer, vote_timer) in update_settings handler
- [X] T016 [US1] Implement custom word list validation (min 10 words) in update_settings handler
- [X] T017 [US1] Broadcast settings_updated event to all players after successful update
- [X] T018 [US1] Update game_state sync to include settings object for reconnection support

### Frontend Implementation for User Story 1

- [X] T019 [P] [US1] Create gameSettingsStore in frontend/src/stores/gameSettingsStore.js with state: category, customWords, clueRounds, clueTimer, voteTimer, scoringEnabled
- [X] T020 [P] [US1] Implement updateSettings action in gameSettingsStore to send update_settings WebSocket event
- [X] T021 [P] [US1] Implement applySettingsUpdate action in gameSettingsStore to receive settings_updated broadcast
- [X] T022 [P] [US1] Create SettingsPanel component in frontend/src/components/SettingsPanel.vue with form inputs for all settings
- [X] T023 [US1] Add category dropdown to SettingsPanel (Food, Animals, Movies, Objects, Sports, Custom)
- [X] T024 [US1] Add conditional custom words text area to SettingsPanel (shown when category="Custom")
- [X] T025 [US1] Add clue rounds selector to SettingsPanel (1, 2, or 3 rounds)
- [X] T026 [US1] Add clue timer dropdown to SettingsPanel (Off, 10s, 15s, 30s)
- [X] T027 [US1] Add vote timer dropdown to SettingsPanel (30s, 60s, 90s, Unlimited)
- [X] T028 [US1] Add scoring enabled checkbox to SettingsPanel (default: OFF)
- [X] T029 [US1] Implement Save Settings button in SettingsPanel to call updateSettings action
- [X] T030 [US1] Add host-only visibility check (v-if="isHost") to SettingsPanel
- [X] T031 [US1] Integrate SettingsPanel into Lobby view (frontend/src/views/Lobby.vue) with modal/panel toggle
- [X] T032 [US1] Add "Game Settings" button to Lobby view (host only) to open SettingsPanel
- [X] T033 [US1] Display current settings to all players in Lobby view (read-only for non-host)
- [X] T034 [US1] Handle settings_updated WebSocket event to update UI and show toast notification

### Edge Case Handling for User Story 1

- [X] T035 [US1] Handle non-host attempting to update settings (backend returns UNAUTHORIZED, frontend shows error)
- [X] T036 [US1] Validate custom word list has 10+ words (backend validation, frontend shows error message)
- [X] T037 [US1] Prevent settings changes during active game (backend returns GAME_NOT_IN_LOBBY error)
- [X] T038 [US1] Handle settings update while players are joining (broadcast to all current players)
- [X] T039 [US1] Clear custom words field when changing category from Custom to other categories

**Checkpoint**: At this point, User Story 1 should be fully functional - host can configure all settings, all players see updates

---

## Phase 4: User Story 2 - Players Use Clue Timer (Priority: P2)

**Goal**: Display countdown timer during clue phase with audio/haptic warnings and auto-skip at expiration

**Independent Test**: Configure timer in settings, start game, verify timer counts down, warning at 5s, auto-skip at 0s

### Backend Implementation for User Story 2

- [X] T040 [P] [US2] Create ClueTimer dataclass in backend/models.py with fields: duration, started_at, current_player_id
- [X] T041 [P] [US2] Add get_remaining_time() method to ClueTimer class in backend/models.py
- [X] T042 [P] [US2] Add clue_timer optional field to Game dataclass in backend/models.py
- [X] T043 [US2] Implement timer_tick_loop async function in backend/main.py to send tick events every 1 second
- [X] T044 [US2] Implement handle_timer_expiration function in backend/main.py to auto-skip player with "..." clue
- [X] T045 [US2] Update start_player_turn logic in backend/game.py to create ClueTimer when clue_timer setting is not "Off"
- [X] T046 [US2] Broadcast timer_start event when timer is created (includes duration, currentPlayerId)
- [X] T047 [US2] Launch timer_tick_loop background task when timer starts
- [X] T048 [US2] Broadcast timer_tick event every 1 second with remaining time
- [X] T049 [US2] Broadcast timer_expired event when timer reaches 0, record "..." clue, advance to next player
- [X] T050 [US2] Extend submit_clue handler in backend/main.py to stop timer when player submits clue early
- [X] T051 [US2] Broadcast timer_stopped event when player submits clue before expiration

### Frontend Implementation for User Story 2

- [X] T052 [P] [US2] Create useTimerWarning composable in frontend/src/composables/useTimerWarning.js with Web Audio API beep
- [X] T053 [P] [US2] Add Vibration API support to useTimerWarning composable (navigator.vibrate)
- [X] T054 [P] [US2] Create useClueTimer composable in frontend/src/composables/useClueTimer.js with local countdown
- [X] T055 [US2] Implement startTimer function in useClueTimer to begin local countdown from duration
- [X] T056 [US2] Implement syncTimer function in useClueTimer to sync with server tick events (correct drift)
- [X] T057 [US2] Implement stopTimer function in useClueTimer to stop and reset timer
- [X] T058 [US2] Add warning trigger at 5 seconds remaining in useClueTimer (call playBeep + vibrate)
- [X] T059 [P] [US2] Create ClueTimer component in frontend/src/components/ClueTimer.vue to display countdown
- [X] T060 [US2] Add visual warning state to ClueTimer component (red color, pulsing animation at 5s)
- [X] T061 [US2] Integrate ClueTimer component into Game view (frontend/src/views/Game.vue)
- [X] T062 [US2] Show timer to all players (current player sees on input screen, others see as spectators)
- [X] T063 [US2] Handle timer_start WebSocket event to call startTimer composable
- [X] T064 [US2] Handle timer_tick WebSocket event to call syncTimer and update display
- [X] T065 [US2] Handle timer_expired WebSocket event to stop timer, show "..." clue, proceed to next player
- [X] T066 [US2] Handle timer_stopped WebSocket event when player submits clue early

### Edge Case Handling for User Story 2

- [X] T067 [US2] Handle player disconnect during active timer (timer continues on server, expires if no reconnect)
- [X] T068 [US2] Handle timer expiration while player is typing (clear input field, skip turn with "...")
- [X] T069 [US2] Handle network lag causing late tick delivery (client syncs to server value immediately)
- [X] T070 [US2] Handle timer set to "Off" (no timer displayed, unlimited time for clue)
- [X] T071 [US2] Handle player reconnection mid-timer (restore timer state from game_state sync)
- [X] T072 [US2] Ensure timer stops on server when clue submitted (prevent race condition with expiration)

**Checkpoint**: Timer functionality complete - countdown displays, syncs across clients, auto-skips on expiration

---

## Phase 5: User Story 3 - Enhanced Voting Experience (Priority: P2)

**Goal**: Show vote progress (who has voted) and animated reveal of vote results

**Independent Test**: 3+ players vote, verify checkmarks appear, vote count updates, reveal animation plays smoothly

### Backend Implementation for User Story 3

- [X] T073 [US3] Extend record_vote method in backend/game.py to track voted player IDs
- [X] T074 [US3] Broadcast vote_progress event after each vote submission (votedCount, totalCount, voters list)
- [X] T075 [US3] Implement calculate_vote_results method in backend/game.py to tally votes by candidate
- [X] T076 [US3] Broadcast vote_reveal event when voting ends (results, impostorId, eliminated player)
- [X] T077 [US3] Add vote timer support (similar to clue timer) for vote phase if vote_timer != "Unlimited"

### Frontend Implementation for User Story 3

- [X] T078 [P] [US3] Create VoteRevealAnimation component in frontend/src/components/VoteRevealAnimation.vue using Vue TransitionGroup
- [X] T079 [US3] Implement staggered reveal animation (0.3s delay per player, CSS transitions)
- [X] T080 [US3] Add vote bar fill animation in VoteRevealAnimation component (width transition over 0.8s)
- [X] T081 [US3] Update Voting view (frontend/src/views/Voting.vue) to display vote progress counter
- [X] T082 [US3] Add checkmark indicators next to players who have voted in Voting view
- [X] T083 [US3] Hide individual vote choices until reveal (show only "X/Y players voted")
- [X] T084 [US3] Handle vote_progress WebSocket event to update counter and checkmarks in real-time
- [X] T085 [US3] Handle vote_reveal WebSocket event to trigger VoteRevealAnimation component
- [X] T086 [US3] Display vote results with visual emphasis (bars, counts) in VoteRevealAnimation

### Edge Case Handling for User Story 3

- [X] T087 [US3] Handle player disconnect during reveal animation (animation continues for remaining players)
- [X] T088 [US3] Handle rapid successive votes (vote_progress updates accumulate correctly)
- [X] T089 [US3] Handle vote timer expiration with incomplete votes (voting ends, only submitted votes counted)
- [X] T090 [US3] Ensure reveal animation completes within 5 seconds (SC-005 success criteria)

**Checkpoint**: Voting UI enhanced - progress visible, reveal animation smooth and dramatic

---

## Phase 6: User Story 4 - Review Clue History (Priority: P2)

**Goal**: Display all previously given clues during voting phase for review

**Independent Test**: Play multi-round game, enter voting, verify all clues from all rounds visible and scrollable

### Backend Implementation for User Story 4

- [X] T091 [US4] Extend Clue dataclass in backend/models.py to add round_number field
- [X] T092 [US4] Update submit_clue logic in backend/game.py to record current_round with each clue
- [X] T093 [US4] Ensure game_state sync includes all clues with round numbers for voting phase

### Frontend Implementation for User Story 4

- [X] T094 [P] [US4] Create ClueHistory component in frontend/src/components/ClueHistory.vue
- [X] T095 [US4] Group clues by round number in ClueHistory component (Round 1, Round 2, Round 3 headers)
- [X] T096 [US4] Display clues in chronological order (oldest to newest) within each round
- [X] T097 [US4] Make ClueHistory scrollable (CSS: overflow-y: auto) when content exceeds screen height
- [X] T098 [US4] Show player name and clue text for each entry (e.g., "Alice: fluffy and cute")
- [X] T099 [US4] Integrate ClueHistory component into Voting view (frontend/src/views/Voting.vue)
- [X] T100 [US4] Keep ClueHistory visible throughout entire voting and discussion phase

### Edge Case Handling for User Story 4

- [X] T101 [US4] Handle multi-round games (2-3 rounds) with proper round header separation
- [X] T102 [US4] Optimize scroll performance for 20+ clues on mobile devices (SC-006 success criteria)
- [X] T103 [US4] Handle single-round games (no round headers needed, just clue list)
- [X] T104 [US4] Ensure clue history persists during entire voting phase (not cleared prematurely)

**Checkpoint**: Clue history functional - all clues visible, properly organized, scrollable on mobile

---

## Phase 7: User Story 5 - Track Scores Across Games (Priority: P3)

**Goal**: Optional scoring system with leaderboard showing cumulative points across multiple games

**Independent Test**: Enable scoring, play multiple games, verify points accumulate correctly and leaderboard updates

### Backend Implementation for User Story 5

- [ ] T105 [P] [US5] Extend Player dataclass in backend/models.py to add total_score field (default: 0)
- [ ] T106 [US5] Implement calculate_scores method in backend/game.py with scoring rules (non-impostor +1, impostor +2/+N)
- [ ] T107 [US5] Add non-impostor scoring logic: +1 point if voted for impostor AND impostor eliminated
- [ ] T108 [US5] Add impostor scoring logic: +2 points if survived voting phase
- [ ] T109 [US5] Add impostor scoring logic: +1 point per incorrect vote received
- [ ] T110 [US5] Update Player.total_score after each game when scoring is enabled
- [ ] T111 [US5] Broadcast scores_update event after game ends (roundPoints, totalScores, playerNames, impostorId, impostorEliminated)
- [ ] T112 [US5] Implement get_leaderboard method in backend/game.py to sort players by score (desc) then name (asc)
- [ ] T113 [US5] Broadcast leaderboard_update event after scores_update (ranked player list)
- [ ] T114 [US5] Reset scores to 0 when new players join lobby (FR-036)

### Frontend Implementation for User Story 5

- [ ] T115 [P] [US5] Create scoreStore in frontend/src/stores/scoreStore.js with state: roundPoints, totalScores, leaderboard, scoringEnabled
- [ ] T116 [P] [US5] Implement updateScores action in scoreStore to handle scores_update event
- [ ] T117 [P] [US5] Implement updateLeaderboard action in scoreStore to handle leaderboard_update event
- [ ] T118 [P] [US5] Add getPlayerScore getter in scoreStore to retrieve individual player scores
- [ ] T119 [P] [US5] Add getPlayerRank getter in scoreStore to retrieve player's leaderboard position
- [ ] T120 [P] [US5] Create Leaderboard component in frontend/src/components/Leaderboard.vue
- [ ] T121 [US5] Display ranked players with avatars, names, and scores in Leaderboard component
- [ ] T122 [US5] Highlight current player's position in leaderboard
- [ ] T123 [US5] Add rank transition animations (slide up/down) when positions change
- [ ] T124 [US5] Integrate Leaderboard into Lobby view (only visible when scoring enabled)
- [ ] T125 [US5] Update Reveal view (frontend/src/views/Reveal.vue) to show points earned per player when scoring enabled
- [ ] T126 [US5] Display cumulative totals on Reveal screen (e.g., "+1 point (Total: 3)")
- [ ] T127 [US5] Hide all scoring UI when scoring is disabled (FR-038)

### Edge Case Handling for User Story 5

- [ ] T128 [US5] Handle player disconnect before scoring (disconnected players earn 0 points)
- [ ] T129 [US5] Handle impostor disconnect before reveal (no survival points awarded)
- [ ] T130 [US5] Handle tied scores (sort alphabetically by name as tie-breaker)
- [ ] T131 [US5] Handle new player joining mid-session (starts with 0 points, added to leaderboard)
- [ ] T132 [US5] Ensure scores persist across "Play Again" within same lobby session
- [ ] T133 [US5] Verify leaderboard updates within 1 second after game ends (SC-007 success criteria)

**Checkpoint**: Scoring system complete - points calculated correctly, leaderboard displays and updates

---

## Phase 8: User Story 6 - Enhanced Lobby Experience (Priority: P3)

**Goal**: Lobby enhancements including avatars, ready status, chat, emoji reactions, and kick functionality

**Independent Test**: Multiple players in lobby using avatars, ready status, chat, emojis, and host kicking a player

### Backend Implementation for User Story 6

- [ ] T134 [P] [US6] Extend Player dataclass in backend/models.py to add avatar_color field
- [ ] T135 [P] [US6] Extend Player dataclass in backend/models.py to add ready_status field (default: False)
- [ ] T136 [P] [US6] Create ChatMessage dataclass in backend/models.py with fields: player_id, player_name, content, timestamp
- [ ] T137 [P] [US6] Add chat_messages list to Game dataclass in backend/models.py (in-memory only, max 100 messages)
- [ ] T138 [US6] Implement avatar color assignment in add_player method in backend/game.py (use player index % 10)
- [ ] T139 [US6] Add toggle_ready WebSocket handler in backend/main.py to flip ready_status
- [ ] T140 [US6] Broadcast ready_status_changed event after ready toggle (playerId, playerName, ready)
- [ ] T141 [US6] Add chat_message WebSocket handler in backend/main.py to process chat messages
- [ ] T142 [US6] Validate chat message length (1-200 chars) and truncate if needed
- [ ] T143 [US6] Add chat message to game.chat_messages list (keep last 100 messages)
- [ ] T144 [US6] Broadcast chat_message event to all players (playerId, playerName, content, timestamp)
- [ ] T145 [US6] Add emoji_reaction WebSocket handler in backend/main.py to validate and broadcast emoji
- [ ] T146 [US6] Validate emoji is one of supported emojis (6+ supported, see research.md)
- [ ] T147 [US6] Broadcast emoji_reaction event to all players (playerId, playerName, emoji, timestamp)
- [ ] T148 [US6] Add kick_player WebSocket handler in backend/main.py with host-only validation
- [ ] T149 [US6] Validate kick target is not host and player exists
- [ ] T150 [US6] Remove player from game.players dictionary
- [ ] T151 [US6] Send player_kicked event to kicked player only (with disconnect message)
- [ ] T152 [US6] Broadcast player_left event to remaining players (playerId, playerName, reason="kicked")
- [ ] T153 [US6] Extend player_joined event to include avatarColor, readyStatus, totalScore fields

### Frontend Implementation for User Story 6

- [ ] T154 [P] [US6] Extend lobbyStore in frontend/src/stores/lobbyStore.js to track players array with avatars
- [ ] T155 [P] [US6] Implement toggleReady action in lobbyStore to send toggle_ready event
- [ ] T156 [P] [US6] Implement kickPlayer action in lobbyStore to send kick_player event (host only)
- [ ] T157 [P] [US6] Implement updatePlayerReady action to handle ready_status_changed event
- [ ] T158 [P] [US6] Create chatStore in frontend/src/stores/chatStore.js with messages and recentEmojis state
- [ ] T159 [P] [US6] Implement sendMessage action in chatStore to send chat_message event
- [ ] T160 [P] [US6] Implement addMessage action in chatStore to handle incoming chat messages (keep last 100)
- [ ] T161 [P] [US6] Implement sendEmoji action in chatStore to send emoji_reaction event
- [ ] T162 [P] [US6] Implement showEmoji action in chatStore to display emoji with 3s fade-out
- [ ] T163 [P] [US6] Create ChatBox component in frontend/src/components/ChatBox.vue with scrollable message feed
- [ ] T164 [US6] Add chat input field with 200 character limit to ChatBox component
- [ ] T165 [US6] Add Send button to ChatBox component (min 44px height for touch)
- [ ] T166 [US6] Implement auto-scroll to latest message in ChatBox (when user is at bottom)
- [ ] T167 [US6] Handle Enter key to send message in ChatBox input
- [ ] T168 [P] [US6] Create EmojiSelector component in frontend/src/components/EmojiSelector.vue with 6+ emoji buttons
- [ ] T169 [US6] Add emoji tap targets (min 44px) to EmojiSelector component
- [ ] T170 [P] [US6] Create EmojiReactions component in frontend/src/components/EmojiReactions.vue to display floating emojis
- [ ] T171 [US6] Implement emoji pop animation and 3-second fade-out in EmojiReactions
- [ ] T172 [US6] Stack multiple simultaneous emojis vertically in EmojiReactions
- [ ] T173 [US6] Update Lobby view to display colored circle avatars with player initials
- [ ] T174 [US6] Use avatar_color from player data as background color for avatar circles
- [ ] T175 [US6] Display player initials (first 2 chars of name, uppercase) in avatar circles
- [ ] T176 [US6] Add ready status indicator (checkmark/badge) next to ready players in Lobby
- [ ] T177 [US6] Add "Ready" button for non-host players in Lobby (toggles ready status)
- [ ] T178 [US6] Add host badge to host player in Lobby view
- [ ] T179 [US6] Add click handler to player avatars for host to show kick option (host only, non-host players)
- [ ] T180 [US6] Show kick confirmation dialog before sending kick_player event
- [ ] T181 [US6] Integrate ChatBox component into Lobby view
- [ ] T182 [US6] Integrate EmojiSelector into Lobby view
- [ ] T183 [US6] Integrate EmojiReactions overlay in Lobby view near player avatars
- [ ] T184 [US6] Handle ready_status_changed WebSocket event to update UI
- [ ] T185 [US6] Handle chat_message WebSocket event to add to chat feed
- [ ] T186 [US6] Handle emoji_reaction WebSocket event to display emoji near sender's avatar
- [ ] T187 [US6] Handle player_kicked WebSocket event (show modal, disconnect, navigate to home)
- [ ] T188 [US6] Handle player_left WebSocket event to remove player from lobby and show toast

### Edge Case Handling for User Story 6

- [ ] T189 [US6] Handle rapid chat message spam (no rate limiting per spec, but limit to 200 chars)
- [ ] T190 [US6] Handle 4+ simultaneous emoji reactions (stack vertically without overlap)
- [ ] T191 [US6] Handle host trying to kick themselves (backend rejects, frontend doesn't show option)
- [ ] T192 [US6] Handle non-host trying to kick (backend returns UNAUTHORIZED error)
- [ ] T193 [US6] Handle kick during active game (backend rejects with GAME_NOT_IN_LOBBY error)
- [ ] T194 [US6] Handle avatar color assignment for 8+ players (colors repeat using modulo)
- [ ] T195 [US6] Handle chat history lost on reconnect (in-memory only, expected per spec)
- [ ] T196 [US6] Handle ready status when host starts game (cosmetic only, doesn't block game start)
- [ ] T197 [US6] Ensure chat messages appear within 1 second on all devices (SC-010 success criteria)
- [ ] T198 [US6] Ensure emoji reactions appear within 1 second and fade smoothly (SC-009 success criteria)
- [ ] T199 [US6] Ensure avatars are visually distinct for 8 players (SC-008 success criteria)
- [ ] T200 [US6] Ensure kick completes within 2 seconds (SC-011 success criteria)

**Checkpoint**: Lobby enhancements complete - avatars, ready, chat, emoji, kick all functional

---

## Phase 9: User Story 7 - More Word Variety (Priority: P4)

**Goal**: Expand word categories to 50+ words each and add new categories (Movies, Objects, Sports)

**Independent Test**: Select each category, play 10+ games, verify no repeated words and helper clues work

### Backend Implementation for User Story 7

- [X] T201 [P] [US7] Expand Food category in backend/words.py from 10 to 50+ words
- [X] T202 [P] [US7] Expand Animals category in backend/words.py from 10 to 50+ words
- [X] T203 [P] [US7] Create Movies category in backend/words.py with 50+ movie titles (must include: inception, avatar, titanic, jaws, frozen, shrek, gladiator, rocky, alien, psycho)
- [X] T204 [P] [US7] Create Objects category in backend/words.py with 50+ common objects (must include: chair, phone, umbrella, clock, mirror, lamp, keyboard, bottle, scissors, wallet)
- [X] T205 [P] [US7] Create Sports category in backend/words.py with 50+ sports terms (must include: soccer, tennis, swimming, basketball, hockey, golf, boxing, running, skiing, cycling)
- [X] T206 [US7] Add 5 helper clues per word for Food category
- [X] T207 [US7] Add 5 helper clues per word for Animals category
- [X] T208 [US7] Add 5 helper clues per word for Movies category
- [X] T209 [US7] Add 5 helper clues per word for Objects category
- [X] T210 [US7] Add 5 helper clues per word for Sports category
- [X] T211 [US7] Update word selection logic in backend/game.py to use expanded lists based on settings.category
- [X] T212 [US7] Ensure random word selection without immediate repetition across games

### Frontend Implementation for User Story 7

- [X] T213 [US7] Add "Movies" option to category dropdown in SettingsPanel component
- [X] T214 [US7] Add "Objects" option to category dropdown in SettingsPanel component
- [X] T215 [US7] Add "Sports" option to category dropdown in SettingsPanel component

### Edge Case Handling for User Story 7

- [X] T216 [US7] Verify no word repetition across 10+ consecutive games (SC-012 success criteria)
- [X] T217 [US7] Verify helper clues work for impostor's first turn in new categories
- [X] T218 [US7] Handle Custom category (no helper clues, user-provided words only)
- [X] T219 [US7] Ensure at least 50 words per category (FR-054 to FR-058 compliance)

**Checkpoint**: Word variety expanded - all categories have 50+ words, new categories available

---

## Phase 10: Multi-Round Gameplay Integration

**Goal**: Integrate multi-round support across relevant user stories

**Independent Test**: Configure 2 or 3 clue rounds, verify rounds advance correctly, clue validation across rounds

### Implementation for Multi-Round Support

- [ ] T220 [US1] Sync Game.total_rounds with GameSettings.clue_rounds when settings updated
- [ ] T221 [US2] Ensure timer creates for each player in each round (reset per round)
- [ ] T222 [US4] Ensure clue history displays round headers for multi-round games
- [ ] T223 Update advance_turn logic in backend/game.py to increment current_round when round completes
- [ ] T224 Ensure all clues from all rounds persist for voting phase
- [ ] T225 Extend clue validation in backend/game.py to check against all previous rounds (FR-065)
- [ ] T226 Reset clue validation state when starting new game via "Play Again"
- [ ] T227 Test 1-round game (current MVP behavior)
- [ ] T228 Test 2-round game (clues from both rounds, then voting)
- [ ] T229 Test 3-round game (clues from all three rounds, then voting)

---

## Phase 11: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T230 [P] Update CLAUDE.md documentation with feature 002 status
- [ ] T231 [P] Update README.md or GAME_RULES.md to document new features (settings, timers, scoring, etc.)
- [ ] T232 [P] Add mobile responsiveness verification (320px minimum viewport) across all new components
- [ ] T233 [P] Ensure all tap targets are 44px+ (buttons, emoji selectors, settings inputs)
- [ ] T234 [P] Optimize WebSocket message size (ensure events are minimal)
- [ ] T235 [P] Add error handling for all WebSocket events (connection loss, invalid data)
- [ ] T236 [P] Add logging for all new features (settings changes, timer events, scoring calculations)
- [ ] T237 Verify constitution compliance (no external dependencies added)
- [ ] T238 Run through quickstart.md manual testing checklist (all phases)
- [ ] T239 Performance test: Timer sync within 500ms (SC-002)
- [ ] T240 Performance test: Auto-skip within 1s of expiration (SC-003)
- [ ] T241 Performance test: Vote count updates within 1s (SC-004)
- [ ] T242 Performance test: Vote reveal completes in <5s (SC-005)
- [ ] T243 Performance test: Scroll 20+ clues without lag on mobile (SC-006)
- [ ] T244 Performance test: Leaderboard updates within 1s (SC-007)
- [ ] T245 Performance test: Avatars distinct for 8 players (SC-008)
- [ ] T246 Performance test: Emoji reactions within 1s (SC-009)
- [ ] T247 Performance test: Chat messages within 1s (SC-010)
- [ ] T248 Performance test: Kick player within 2s (SC-011)
- [ ] T249 Performance test: No repeated words in 10+ games (SC-012)
- [ ] T250 Test on real phones connected to local network (multiple devices)
- [ ] T251 Code cleanup and refactoring (remove console.logs, fix linting issues)
- [ ] T252 Security review: Validate all WebSocket inputs on backend
- [ ] T253 Security review: Ensure host-only actions are validated
- [ ] T254 Final integration test: Play full game with all features enabled (settings, timers, scoring, chat, multi-round)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-9)**: All depend on Foundational phase completion
  - User Story 1 (P1) can proceed immediately after Foundational
  - User Stories 2-4 (P2) can proceed in parallel after US1 (settings needed for timer/voting config)
  - User Stories 5-6 (P3) can proceed in parallel after US1
  - User Story 7 (P4) can proceed in parallel after US1
- **Multi-Round (Phase 10)**: Depends on US1, US2, US4 completion
- **Polish (Phase 11)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Foundation only - No dependencies on other stories
- **User Story 2 (P2)**: Depends on US1 (needs settings for timer configuration) - Otherwise independent
- **User Story 3 (P2)**: Foundation only - Independent of other stories
- **User Story 4 (P2)**: Foundation only - Independent of other stories
- **User Story 5 (P3)**: Depends on US1 (needs settings for scoring toggle) - Otherwise independent
- **User Story 6 (P3)**: Foundation only - Independent of other stories (avatars, chat, ready, kick are lobby-only)
- **User Story 7 (P4)**: Depends on US1 (category selection in settings) - Otherwise independent

### Within Each User Story

- Backend models before services
- Backend services before WebSocket handlers
- Frontend stores before components
- Frontend components before view integration
- WebSocket event handlers last (connect backend to frontend)
- Edge case handling after core implementation

### Parallel Opportunities

**Phase 2 (Foundational)**: Tasks T007-T008 can run in parallel

**Phase 3 (US1)**:
- Backend: T009-T010 (models) in parallel
- Frontend: T019-T022 (store + components scaffolding) in parallel

**Phase 4 (US2)**:
- Backend: T040-T042 (models) in parallel
- Frontend: T052-T054 (composables) in parallel, T059 (component scaffold) in parallel

**Phase 5 (US3)**:
- Frontend: T078 (component scaffold) can start early

**Phase 6 (US4)**:
- Frontend: T094 (component scaffold) can start early

**Phase 7 (US5)**:
- Backend: T105 (model extension) can start early
- Frontend: T115-T120 (store + component scaffolds) in parallel

**Phase 8 (US6)**:
- Backend: T134-T137 (all model extensions) in parallel
- Frontend: T154-T162 (all store scaffolds) in parallel, T163-T170 (all component scaffolds) in parallel

**Phase 9 (US7)**:
- Backend: T201-T205 (all word list expansions) in parallel

**Phase 11 (Polish)**:
- Documentation tasks (T230-T231) in parallel
- Responsiveness checks (T232-T234) in parallel
- Error handling (T235-T236) in parallel
- Performance tests (T239-T249) in parallel after implementation complete

---

## Parallel Example: User Story 1 (Game Settings)

```bash
# Backend models (parallel):
Task T009: "Create GameSettings dataclass in backend/models.py"
Task T010: "Extend Game dataclass in backend/models.py"

# Frontend store + components (parallel):
Task T019: "Create gameSettingsStore in frontend/src/stores/gameSettingsStore.js"
Task T020: "Implement updateSettings action in gameSettingsStore"
Task T021: "Implement applySettingsUpdate action in gameSettingsStore"
Task T022: "Create SettingsPanel component in frontend/src/components/SettingsPanel.vue"

# Then sequentially: backend handlers → frontend integration → edge cases
```

---

## Parallel Example: User Story 6 (Lobby Enhancements)

```bash
# Backend models (parallel):
Task T134: "Extend Player with avatar_color"
Task T135: "Extend Player with ready_status"
Task T136: "Create ChatMessage dataclass"
Task T137: "Add chat_messages list to Game"

# Frontend stores (parallel):
Task T154: "Extend lobbyStore"
Task T158: "Create chatStore"

# Frontend components (parallel):
Task T163: "Create ChatBox component"
Task T168: "Create EmojiSelector component"
Task T170: "Create EmojiReactions component"
Task T120: "Create Leaderboard component" (if scoring enabled)

# Integration and edge cases follow sequentially
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (review design docs)
2. Complete Phase 2: Foundational (backup files, create utilities)
3. Complete Phase 3: User Story 1 (game settings)
4. **STOP and VALIDATE**: Test settings panel, host-only access, all options work
5. Deploy/demo if ready

### Incremental Delivery (Recommended)

1. **Sprint 1**: Setup + Foundational + US1 (Settings) → MVP deployed
2. **Sprint 2**: US2 (Timers) → Test independently → Deploy
3. **Sprint 3**: US3 (Voting UI) + US4 (Clue History) → Test independently → Deploy
4. **Sprint 4**: US5 (Scoring) + US6 (Lobby) → Test independently → Deploy
5. **Sprint 5**: US7 (Word Variety) + Multi-Round + Polish → Final deployment

Each sprint delivers working, testable features without breaking previous functionality.

### Parallel Team Strategy

With multiple developers:

1. **Week 1**: Team completes Setup + Foundational together
2. **Week 2** (after Foundational complete):
   - Developer A: User Story 1 (Settings) - P1 priority
   - Developer B: User Story 7 (Word Lists) - Can start early, minimal dependencies
3. **Week 3**:
   - Developer A: User Story 2 (Timers) - Depends on US1
   - Developer B: User Story 3 (Voting UI) - Independent
   - Developer C: User Story 4 (Clue History) - Independent
4. **Week 4**:
   - Developer A: User Story 5 (Scoring) - Depends on US1
   - Developer B: User Story 6 (Lobby) - Independent
5. **Week 5**: Team integrates Multi-Round + Polish together

---

## Notes

- **[P] tasks** = different files, no dependencies (can run in parallel)
- **[Story] label** maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Manual testing only (per Constitution principle II)
- Test on real phones connected to local network after each story
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Edge cases are critical - don't skip them (they prevent production issues)
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

---

## Task Summary

**Total Tasks**: 254
**Setup Phase**: 4 tasks
**Foundational Phase**: 4 tasks
**User Story 1 (P1)**: 31 tasks (T009-T039)
**User Story 2 (P2)**: 33 tasks (T040-T072)
**User Story 3 (P2)**: 18 tasks (T073-T090)
**User Story 4 (P2)**: 14 tasks (T091-T104)
**User Story 5 (P3)**: 29 tasks (T105-T133)
**User Story 6 (P3)**: 67 tasks (T134-T200)
**User Story 7 (P4)**: 19 tasks (T201-T219)
**Multi-Round Integration**: 10 tasks (T220-T229)
**Polish & Testing**: 25 tasks (T230-T254)

**Parallel Opportunities**: 60+ tasks marked [P] across all phases
**Independent Test Criteria**: Defined for each user story phase
**MVP Scope**: Phase 1 + Phase 2 + Phase 3 (User Story 1 only) = ~39 tasks
