# Quickstart: Enhanced Game Experience Implementation

**Feature**: 002-game-enhancements | **Phase**: 1 - Design | **Date**: 2026-02-06

This guide provides a step-by-step implementation roadmap for the game enhancements feature.

---

## Prerequisites

Before implementing this feature, ensure:
- ✅ MVP (spec 001-core-game-mvp) is fully implemented and working
- ✅ Backend: Python 3.9+, FastAPI, WebSocket, SQLite are set up
- ✅ Frontend: Vue.js 3, Vite, Tailwind CSS, Pinia are installed
- ✅ Game runs successfully on local network with basic functionality

---

## Implementation Priority

Follow **P1 → P2 → P3 → P4** order from feature spec (per Constitution principle II: incremental implementation):

| Priority | Feature Area | Effort | Dependencies |
|----------|--------------|--------|--------------|
| **P1** | Game Settings (host configuration) | Medium | None (standalone) |
| **P2** | Clue Timer + Voting UI + Clue History | High | P1 (settings) |
| **P3** | Scoring System + Lobby Enhancements | High | P1 (settings for scoring toggle) |
| **P4** | Expanded Word Lists | Low | None (standalone) |

---

## Phase 1: Game Settings (P1) - **Start Here**

**Goal**: Enable host to configure game parameters before starting.

### Backend Tasks

1. **Extend Data Models** (`backend/models.py`):
   ```python
   @dataclass
   class GameSettings:
       category: str = "Food"
       custom_words: Optional[List[str]] = None
       clue_rounds: int = 1
       clue_timer: str = "Off"
       vote_timer: str = "60s"
       scoring_enabled: bool = False

   @dataclass
   class Game:
       # ... existing fields
       settings: GameSettings = field(default_factory=lambda: GameSettings())
       current_round: int = 1
       total_rounds: int = 1  # Synced with settings.clue_rounds
   ```

2. **Update SQLite Schema** (`backend/database.py`):
   - Add `settings` JSON column to `games` table
   - Migration: Existing games get default settings

3. **Add WebSocket Handler** (`backend/main.py`):
   ```python
   if data["type"] == "update_settings":
       if player_id != game.host_id:
           await send_error(ws, "UNAUTHORIZED", "Only host can update settings")
           return

       new_settings = GameSettings(**data["settings"])
       game.settings = new_settings
       game.total_rounds = new_settings.clue_rounds

       await broadcast_to_game(game_code, {
           "type": "settings_updated",
           "settings": asdict(new_settings),
           "updatedBy": player_id,
           "updatedByName": game.players[player_id].name
       })
   ```

### Frontend Tasks

4. **Create Settings Store** (`frontend/src/stores/gameSettingsStore.js`):
   ```javascript
   export const useGameSettingsStore = defineStore('gameSettings', {
     state: () => ({
       category: 'Food',
       customWords: null,
       clueRounds: 1,
       clueTimer: 'Off',
       voteTimer: '60s',
       scoringEnabled: false
     }),
     actions: {
       updateSettings(settings) {
         ws.send(JSON.stringify({ type: 'update_settings', settings }))
       }
     }
   })
   ```

5. **Create Settings Panel Component** (`frontend/src/components/SettingsPanel.vue`):
   - Form with dropdowns for category, rounds, timers
   - Checkbox for scoring
   - Text area for custom words (shown when category="Custom")
   - Save button sends `update_settings` event
   - Only visible to host (v-if="isHost")

6. **Integrate in Lobby View** (`frontend/src/views/Lobby.vue`):
   - Add "Game Settings" button (host only)
   - Show/hide SettingsPanel modal
   - Display current settings to all players (read-only for non-host)

### Testing

- Host can open settings, change all options, save
- Non-host cannot access settings panel
- All players see updated settings after host saves
- Custom category requires 10+ words (validation error if not)

**Success**: ✅ SC-001 - Host can configure all settings within 30 seconds

---

## Phase 2: Clue Timer (P2)

**Goal**: Add countdown timer during clue phase with auto-skip.

### Backend Tasks

1. **Add ClueTimer Model** (`backend/models.py`):
   ```python
   @dataclass
   class ClueTimer:
       duration: int
       started_at: float
       current_player_id: str

       def get_remaining(self) -> int:
           elapsed = time.time() - self.started_at
           return max(0, self.duration - int(elapsed))

   @dataclass
   class Game:
       # ... existing fields
       clue_timer: Optional[ClueTimer] = None
   ```

2. **Add Timer Loop** (`backend/main.py`):
   ```python
   async def timer_tick_loop(game_code: str):
       game = get_game(game_code)
       while game.clue_timer:
           remaining = game.clue_timer.get_remaining()
           await broadcast_to_game(game_code, {
               "type": "timer_tick",
               "remaining": remaining
           })

           if remaining == 0:
               await handle_timer_expiration(game_code)
               break

           await asyncio.sleep(1)

   async def handle_timer_expiration(game_code: str):
       game = get_game(game_code)
       player_id = game.clue_timer.current_player_id
       game.submit_clue(player_id, "...")  # Auto-skip
       game.clue_timer = None

       await broadcast_to_game(game_code, {
           "type": "timer_expired",
           "playerId": player_id,
           "nextPlayer": game.get_next_player()
       })
   ```

3. **Start Timer on Turn Begin**:
   ```python
   def start_player_turn(player_id):
       if game.settings.clue_timer != "Off":
           duration = int(game.settings.clue_timer.replace("s", ""))
           game.clue_timer = ClueTimer(duration, time.time(), player_id)
           asyncio.create_task(timer_tick_loop(game_code))

       await broadcast_to_game(game_code, {
           "type": "timer_start",
           "duration": duration,
           "currentPlayerId": player_id
       })
   ```

### Frontend Tasks

4. **Create Timer Composable** (`frontend/src/composables/useClueTimer.js`):
   - See implementation in [research.md](./research.md#6-timer-synchronization-strategy)
   - Handles local countdown, server sync, warning at 5s

5. **Create Timer Warning Composable** (`frontend/src/composables/useTimerWarning.js`):
   - See implementation in [research.md](./research.md#1-audiohaptics-for-timer-warnings)
   - Web Audio API beep + Vibration API

6. **Add Timer Display to Game View** (`frontend/src/views/Game.vue`):
   ```vue
   <div v-if="timerActive" class="clue-timer">
     <div class="timer-circle" :class="{ 'warning': remaining <= 5 }">
       {{ remaining }}
     </div>
   </div>
   ```

### Testing

- Timer appears when player's turn starts (if enabled)
- All players see timer counting down in sync
- Warning (beep + vibrate) at 5 seconds
- Auto-skip at 0 seconds, "..." clue recorded
- Timer stops when player submits clue early

**Success**: ✅ SC-002, SC-003 - Timer sync within 500ms, auto-skip within 1s

---

## Phase 3: Voting UI Enhancements (P2)

**Goal**: Show vote progress and animated reveal.

### Backend Tasks

1. **Track Vote Progress** (`backend/game.py`):
   ```python
   def record_vote(self, voter_id: str, target_id: str):
       self.votes[voter_id] = target_id

       # Broadcast vote progress
       voted_count = len(self.votes)
       total_count = len(self.players)
       return {
           "type": "vote_progress",
           "votedCount": voted_count,
           "totalCount": total_count,
           "voters": list(self.votes.keys())  # Who has voted (not who they voted for)
       }
   ```

2. **Send Vote Reveal** (`backend/main.py`):
   ```python
   async def handle_voting_end(game_code):
       game = get_game(game_code)
       vote_results = game.calculate_vote_results()

       await broadcast_to_game(game_code, {
           "type": "vote_reveal",
           "results": vote_results,  # { player_id: vote_count }
           "impostorId": game.impostor_id,
           "eliminated": vote_results["eliminated_player_id"]
       })
   ```

### Frontend Tasks

3. **Update Voting View** (`frontend/src/views/Voting.vue`):
   - Display "X/Y players voted" counter (FR-019, FR-020)
   - Show checkmarks next to players who voted (FR-017)
   - Hide individual choices until reveal (FR-018)

4. **Create Vote Reveal Component** (`frontend/src/components/VoteRevealAnimation.vue`):
   - Use Vue `<TransitionGroup>` with CSS transitions (see [research.md](./research.md#2-animation-libraryapproach-for-vote-reveal))
   - Stagger reveal: 0.3s delay per player
   - Animate vote bars filling up

### Testing

- Vote counter updates in real-time as players vote
- Checkmarks appear next to voters (without showing choices)
- Reveal animation plays smoothly when voting ends
- Animation completes within 5 seconds

**Success**: ✅ SC-004, SC-005 - Vote count within 1s, reveal <5s

---

## Phase 4: Clue History (P2)

**Goal**: Display all clues during voting for review.

### Backend Tasks

1. **Extend Clue Model** (`backend/models.py`):
   ```python
   @dataclass
   class Clue:
       player_id: str
       text: str
       round_number: int  # NEW: Track which round
   ```

2. **Include Round Number in Clues**:
   ```python
   def submit_clue(self, player_id: str, text: str):
       clue = Clue(player_id, text, self.current_round)  # Use current_round
       self.clues.append(clue)
   ```

### Frontend Tasks

3. **Create Clue History Component** (`frontend/src/components/ClueHistory.vue`):
   ```vue
   <div class="clue-history">
     <div v-for="round in uniqueRounds" :key="round">
       <h3 v-if="totalRounds > 1">Round {{ round }}</h3>
       <div v-for="clue in getCluesForRound(round)" :key="clue.id">
         <strong>{{ clue.playerName }}:</strong> {{ clue.text }}
       </div>
     </div>
   </div>
   ```

4. **Integrate in Voting View**:
   - Display clue history above voting buttons
   - Make scrollable if content exceeds screen height
   - Keep visible throughout voting and discussion (FR-026)

### Testing

- All clues from all rounds visible during voting
- Round headers separate clues in multi-round games
- Scrollable on mobile (20+ clues)
- Clue history persists throughout voting phase

**Success**: ✅ SC-006 - Scroll 20+ clues without lag on mobile

---

## Phase 5: Scoring System (P3)

**Goal**: Optional scoring with leaderboard.

### Backend Tasks

1. **Extend Player Model** (`backend/models.py`):
   ```python
   @dataclass
   class Player:
       # ... existing fields
       total_score: int = 0
   ```

2. **Implement Scoring Logic** (`backend/game.py`):
   ```python
   def calculate_scores(self, votes: Dict[str, str]) -> Dict[str, int]:
       points = {}
       impostor_votes = sum(1 for v in votes.values() if v == self.impostor_id)
       impostor_eliminated = impostor_votes > len(votes) / 2

       for player_id in self.players:
           earned = 0
           if player_id == self.impostor_id:
               if not impostor_eliminated:
                   earned += 2  # Survival
               earned += impostor_votes  # Incorrect votes
           else:
               if votes.get(player_id) == self.impostor_id and impostor_eliminated:
                   earned += 1  # Correct vote

           points[player_id] = earned
           self.players[player_id].total_score += earned

       return points
   ```

3. **Broadcast Scores After Game**:
   ```python
   if game.settings.scoring_enabled:
       round_points = game.calculate_scores(votes)
       await broadcast_to_game(game_code, {
           "type": "scores_update",
           "roundPoints": round_points,
           "totalScores": {p.id: p.total_score for p in game.players.values()}
       })
   ```

### Frontend Tasks

4. **Create Score Store** (`frontend/src/stores/scoreStore.js`):
   - Track roundPoints and totalScores
   - Compute leaderboard (sorted by score desc, name asc)

5. **Create Leaderboard Component** (`frontend/src/components/Leaderboard.vue`):
   - Display ranked players with avatars
   - Show total score per player
   - Highlight current player's rank

6. **Update Reveal Screen**:
   - Show points earned per player (if scoring enabled)
   - Display cumulative totals

### Testing

- Scoring toggle in settings controls score visibility
- Points calculated correctly (non-impostor +1, impostor +2/+N)
- Leaderboard updates within 1s after game
- Scores accumulate across multiple games
- Tied scores sorted alphabetically

**Success**: ✅ SC-007 - Leaderboard updates within 1s

---

## Phase 6: Lobby Enhancements (P3)

**Goal**: Avatars, ready status, chat, emoji reactions, kick.

### Backend Tasks

1. **Extend Player Model** (`backend/models.py`):
   ```python
   @dataclass
   class Player:
       # ... existing fields
       avatar_color: str = "#FF6B6B"  # Assigned on join
       ready_status: bool = False
   ```

2. **Assign Avatar Colors**:
   ```python
   AVATAR_COLORS = ['#FF6B6B', '#4ECDC4', '#FFD93D', ...]  # 10 colors

   def add_player(name: str) -> Player:
       player_index = len(self.players)
       color = AVATAR_COLORS[player_index % len(AVATAR_COLORS)]
       player = Player(id=..., name=name, avatar_color=color)
       self.players[player.id] = player
       return player
   ```

3. **Add WebSocket Handlers**:
   - `toggle_ready` → broadcast `ready_status_changed`
   - `kick_player` → validate host, send `player_kicked` to target, `player_left` to others
   - `chat_message` → broadcast to all (in-memory storage)
   - `emoji_reaction` → broadcast to all (ephemeral, no storage)

### Frontend Tasks

4. **Update Player Display in Lobby**:
   - Colored circle avatars with initials (FR-039, FR-040)
   - Ready indicator (checkmark) when player is ready
   - Host badge for host player

5. **Create Chat Component** (`frontend/src/components/ChatBox.vue`):
   - Scrollable message feed
   - Input field (200 char limit) + send button
   - Auto-scroll to latest message (FR-052)

6. **Create Emoji Selector** (`frontend/src/components/EmojiSelector.vue`):
   - 6+ emoji buttons
   - Display reactions near player avatars
   - Fade out after 3 seconds (CSS transition)

7. **Add Kick Functionality**:
   - Host sees "Kick" button on click/hover of non-host players
   - Confirmation dialog before kicking
   - Kicked player shown modal + returned to home

### Testing

- Avatars have distinct colors for 8 players
- Ready status toggles correctly
- Chat messages appear within 1s
- Emoji reactions stack and fade smoothly
- Host can kick non-host players in 2 taps

**Success**: ✅ SC-008, SC-009, SC-010, SC-011

---

## Phase 7: Expanded Word Lists (P4)

**Goal**: Add Movies, Objects, Sports categories with 50+ words each.

### Backend Tasks

1. **Expand Word Lists** (`backend/words.py`):
   ```python
   WORD_CATEGORIES = {
       "Food": {
           # Expand from 10 to 50+ words
           "pizza": ["Italian", "cheese", "tomato", "slices", "delivery"],
           # ... 49+ more
       },
       "Animals": {
           # Expand from 10 to 50+ words
       },
       "Movies": {
           "inception": ["dream", "DiCaprio", "sci-fi", "layers", "Nolan"],
           "avatar": ["blue", "aliens", "Cameron", "Pandora", "3D"],
           # ... 48+ more (FR-059)
       },
       "Objects": {
           "chair": ["furniture", "sit", "legs", "wood", "cushion"],
           # ... 49+ more (FR-060)
       },
       "Sports": {
           "soccer": ["football", "goal", "field", "kick", "team"],
           # ... 49+ more (FR-061)
       }
   }
   ```

2. **Update Word Selection Logic**:
   - Select from expanded lists based on `game.settings.category`
   - Ensure random selection without immediate repetition

### Frontend Tasks

3. **Update Settings Panel**:
   - Add "Movies", "Objects", "Sports" to category dropdown
   - Retain existing "Food", "Animals", "Custom"

### Testing

- All 5 categories have 50+ words
- No repeated words across 10+ consecutive games (SC-012)
- Helper clues provided for first-turn impostor in new categories

**Success**: ✅ SC-012, FR-054-FR-062

---

## Multi-Round Implementation (Integrated in P2)

**Goal**: Support 2-3 clue rounds per game.

### Backend Logic

```python
def advance_turn(self):
    # ... existing turn logic

    # Check if round is complete (all players gave clues)
    if all_players_have_given_clues_this_round():
        if self.current_round < self.total_rounds:
            # Start next round
            self.current_round += 1
            self.reset_turn_order()
            return self.get_first_player()
        else:
            # All rounds complete → proceed to voting
            self.state = "voting"
            return None
```

### Frontend Updates

- Clue history shows round headers (Round 1, Round 2, Round 3)
- Clue validation checks against ALL previous rounds (FR-065)

---

## File-by-File Checklist

### Backend Files to Modify

- ✅ `backend/models.py` - Add GameSettings, ClueTimer, extend Game/Player
- ✅ `backend/database.py` - Update schema for settings, avatar_color, ready_status, total_score
- ✅ `backend/main.py` - Add WebSocket handlers (settings, timer, chat, emoji, kick, ready, scoring)
- ✅ `backend/game.py` - Add timer logic, scoring logic, multi-round support
- ✅ `backend/words.py` - Expand word lists to 50+ per category, add new categories

### Frontend Files to Create/Modify

- ✅ `frontend/src/stores/gameSettingsStore.js` - NEW
- ✅ `frontend/src/stores/chatStore.js` - NEW
- ✅ `frontend/src/stores/scoreStore.js` - NEW
- ✅ `frontend/src/components/SettingsPanel.vue` - NEW
- ✅ `frontend/src/components/ClueTimer.vue` - NEW
- ✅ `frontend/src/components/ClueHistory.vue` - NEW
- ✅ `frontend/src/components/VoteRevealAnimation.vue` - NEW
- ✅ `frontend/src/components/ChatBox.vue` - NEW
- ✅ `frontend/src/components/EmojiSelector.vue` - NEW
- ✅ `frontend/src/components/Leaderboard.vue` - NEW
- ✅ `frontend/src/composables/useClueTimer.js` - NEW
- ✅ `frontend/src/composables/useTimerWarning.js` - NEW
- ✅ `frontend/src/views/Lobby.vue` - EXTEND (add avatars, chat, settings button)
- ✅ `frontend/src/views/Game.vue` - EXTEND (add timer, clue history)
- ✅ `frontend/src/views/Voting.vue` - EXTEND (add vote progress, reveal animation)
- ✅ `frontend/src/views/Reveal.vue` - EXTEND (add scoring display)

---

## Testing Checklist

**Manual Testing** (per Constitution II: no automated tests)

### P1: Settings
- [ ] Host can access and modify all settings
- [ ] Non-host cannot access settings
- [ ] Custom category requires 10+ words (validation error)
- [ ] All players see updated settings after save

### P2: Timers
- [ ] Timer displays when clue_timer != "Off"
- [ ] Timer syncs across all clients (within 500ms)
- [ ] Warning (beep + vibrate) at 5 seconds
- [ ] Auto-skip at 0 seconds with "..." clue
- [ ] Timer stops when player submits clue early

### P2: Voting UI
- [ ] Vote count updates in real-time
- [ ] Checkmarks show who voted (not choices)
- [ ] Reveal animation plays smoothly (<5s)
- [ ] Vote results displayed correctly

### P2: Clue History
- [ ] All clues visible during voting
- [ ] Round headers in multi-round games
- [ ] Scrollable on mobile (20+ clues)
- [ ] History persists during voting phase

### P3: Scoring
- [ ] Points calculated correctly (non-impostor +1, impostor +2/+N)
- [ ] Leaderboard updates within 1s
- [ ] Scores accumulate across games
- [ ] Leaderboard hidden when scoring disabled

### P3: Lobby
- [ ] Avatars with distinct colors (8 players)
- [ ] Ready status toggles correctly
- [ ] Chat messages appear within 1s
- [ ] Emoji reactions fade after 3s
- [ ] Host can kick players in 2 taps

### P4: Word Lists
- [ ] All categories have 50+ words
- [ ] No repeated words in 10+ games
- [ ] Helper clues work in new categories

---

## Architecture References

**For detailed design, see**:
- [research.md](./research.md) - Technical decisions and alternatives
- [data-model.md](./data-model.md) - Entity definitions and relationships
- [contracts/](./contracts/) - WebSocket API event schemas
- [plan.md](./plan.md) - Overall plan and constitution check

---

## Next Steps

After completing implementation:
1. Run manual testing checklist above
2. Test on real phones connected to local network
3. Verify all success criteria (SC-001 to SC-015) met
4. If issues found, iterate and fix
5. When complete, move to next feature or spec

**Remember**: Follow constitution principles (local-first, minimal codebase, mobile-first, real-time, fun over features) throughout implementation.
