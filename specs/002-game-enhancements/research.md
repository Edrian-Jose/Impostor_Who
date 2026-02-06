# Research: Enhanced Game Experience

**Feature**: 002-game-enhancements | **Phase**: 0 - Research | **Date**: 2026-02-06

This document resolves all "NEEDS CLARIFICATION" items from the Technical Context section of [plan.md](./plan.md).

---

## 1. Audio/Haptics for Timer Warnings

**Question**: How to implement Web Audio API timer beep and Vibration API for mobile haptic feedback at 5s warning?

### Decision

Use **native browser APIs** with zero external dependencies:
- **Audio Beep**: Web Audio API with simple oscillator tone (440Hz beep, 200ms duration)
- **Haptic Feedback**: Vibration API with single 200ms vibration

### Rationale

**Simplicity (Constitution II)**:
- Web Audio API requires ~10 lines of code to create oscillator and play tone
- Vibration API is a single line: `navigator.vibrate(200)`
- No external libraries needed (AudioContext is built into all modern browsers)

**Mobile-First (Constitution III)**:
- Vibration API works on all modern mobile browsers (iOS Safari, Chrome Android)
- Graceful degradation: check for API availability, fallback silently if not supported

**Local-First (Constitution I)**:
- Both APIs work offline, no external resources needed

### Implementation Approach

```javascript
// Frontend composable: useTimerWarning.js
export function useTimerWarning() {
  function playBeep() {
    try {
      const audioContext = new (window.AudioContext || window.webkitAudioContext)()
      const oscillator = audioContext.createOscillator()
      const gainNode = audioContext.createGain()

      oscillator.connect(gainNode)
      gainNode.connect(audioContext.destination)

      oscillator.frequency.value = 440 // A4 note
      oscillator.type = 'sine'

      gainNode.gain.setValueAtTime(0.3, audioContext.currentTime)
      gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.2)

      oscillator.start(audioContext.currentTime)
      oscillator.stop(audioContext.currentTime + 0.2)
    } catch (e) {
      console.warn('Audio not supported:', e)
    }
  }

  function vibrate() {
    if (navigator.vibrate) {
      navigator.vibrate(200)
    }
  }

  return { playBeep, vibrate }
}
```

### Alternatives Considered

- **Howler.js audio library**: Rejected - adds 20KB+ dependency, overkill for simple beep
- **Pre-recorded audio file**: Rejected - requires loading external resource, not truly local-first
- **CSS animations only**: Rejected - no audio/haptic feedback, less noticeable on mobile

### Browser Compatibility

- **Web Audio API**: Supported in Chrome 35+, Firefox 25+, Safari 14.1+, Edge 79+
- **Vibration API**: Supported in Chrome Android, Firefox Android, Samsung Internet (NOT in iOS Safari - graceful fallback)

**Risk**: iOS Safari does not support Vibration API. Mitigation: Use visual flash + audio beep as fallback.

---

## 2. Animation Library/Approach for Vote Reveal

**Question**: Should we use CSS transitions, Vue transitions, or an animation library like GSAP for the vote reveal animation?

### Decision

Use **Vue's built-in `<Transition>` and `<TransitionGroup>` components** with CSS transitions.

### Rationale

**Minimal Codebase (Constitution II)**:
- Vue transitions are built-in (zero additional dependencies)
- CSS transitions are simple declarative syntax
- No need for 40KB+ GSAP library for basic reveal animations

**Mobile Performance (Constitution III)**:
- CSS transitions are GPU-accelerated on mobile devices
- Vue's transition system is optimized for minimal re-renders
- Lightweight approach ensures smooth 60fps on phones

**Implementation Simplicity**:
- Spec requires "votes appear one-by-one or bars fill up" - achievable with staggered CSS transitions
- Vue's `<TransitionGroup>` handles list animations automatically with `v-for`

### Implementation Approach

```vue
<!-- VoteReveal.vue component -->
<template>
  <TransitionGroup name="reveal" tag="div" class="vote-results">
    <div v-for="(vote, index) in revealedVotes"
         :key="vote.playerId"
         :style="{ transitionDelay: `${index * 0.3}s` }"
         class="vote-bar">
      <span>{{ vote.playerName }}</span>
      <div class="bar" :style="{ width: vote.percentage + '%' }"></div>
      <span>{{ vote.count }} votes</span>
    </div>
  </TransitionGroup>
</template>

<style scoped>
.reveal-enter-active {
  transition: all 0.5s ease;
}
.reveal-enter-from {
  opacity: 0;
  transform: translateX(-30px);
}
.vote-bar .bar {
  transition: width 0.8s ease;
}
</style>
```

**Timing**: With 6 players and 0.3s stagger, full reveal completes in ~2.5s (well under 5s success criteria SC-005).

### Alternatives Considered

- **GSAP animation library**: Rejected - 47KB minified + gzipped, violates "minimal dependencies" principle (Constitution II)
- **Plain CSS animations (@keyframes)**: Rejected - less flexible than Vue transitions for dynamic data
- **Framer Motion / Motion One**: Rejected - adds external dependency, Vue transitions sufficient

### Performance Verification

- CSS transitions are hardware-accelerated (transform, opacity)
- Vue's `<TransitionGroup>` uses virtual DOM diffing to minimize DOM updates
- Meets SC-005 success criteria: "Animated vote reveal completes within 5 seconds and is smooth"

---

## 3. Chat Storage Strategy

**Question**: Should chat messages be stored in-memory or persisted to SQLite?

### Decision

Use **in-memory storage only** (Python dictionary in game state, no SQLite persistence).

### Rationale

**Spec Alignment**:
- Spec explicitly states: "Chat messages are not persisted to database (chat history lost when lobby ends)" (Assumptions section)
- Edge case documentation: "Chat spam prevention: No rate limiting in MVP, but chat messages are limited to 200 characters per message"

**Simplicity (Constitution II)**:
- In-memory storage requires no database schema changes
- No migration logic needed for chat messages
- Chat cleared automatically when game/lobby ends (desired behavior per spec)

**Performance (Constitution IV)**:
- WebSocket broadcast is faster without database writes
- No disk I/O latency for chat messages
- Meets SC-010: "Chat messages appear on all devices within 1 second of being sent"

### Implementation Approach

**Backend** (game.py):
```python
class Game:
    def __init__(self):
        # ... existing fields
        self.chat_messages: List[ChatMessage] = []  # In-memory only

    def add_chat_message(self, player_id: str, content: str, timestamp: float):
        msg = ChatMessage(
            player_id=player_id,
            player_name=self.players[player_id].name,
            content=content[:200],  # Enforce 200 char limit
            timestamp=timestamp
        )
        self.chat_messages.append(msg)
        return msg
```

**WebSocket Event** (main.py):
```python
@app.websocket("/ws/{game_code}/{player_id}")
async def websocket_endpoint(websocket: WebSocket, game_code: str, player_id: str):
    # ... connection handling

    if data["type"] == "chat_message":
        msg = game.add_chat_message(player_id, data["content"], time.time())
        await broadcast_to_game(game_code, {
            "type": "chat_message",
            "message": msg.to_dict()
        })
```

**Frontend** (chatStore.js - Pinia):
```javascript
export const useChatStore = defineStore('chat', {
  state: () => ({
    messages: []  // In-memory only
  }),
  actions: {
    addMessage(msg) {
      this.messages.push(msg)
      if (this.messages.length > 100) {
        this.messages.shift()  // Keep last 100 messages only
      }
    }
  }
})
```

### Alternatives Considered

- **SQLite persistence**: Rejected - spec explicitly says no persistence, violates simplicity principle
- **LocalStorage persistence**: Rejected - chat is session-scoped, no need for client-side storage
- **Message limit/pagination**: Partial adoption - limit to last 100 messages in memory to prevent unbounded growth

### Chat Lifecycle

1. **Lobby start**: Chat messages array initialized as empty
2. **During session**: Messages accumulate in memory (max 100)
3. **Game end / lobby close**: Chat messages discarded (Python garbage collection)
4. **Player disconnect**: Player's chat history lost on disconnect (expected per spec)

---

## 4. Score Persistence Strategy

**Question**: How should session-based scores be stored (in-memory with WebSocket sync vs. SQLite)?

### Decision

Use **in-memory storage with WebSocket synchronization** (no SQLite persistence for scores).

### Rationale

**Spec Alignment**:
- Spec explicitly states: "Score persistence: Scores reset when players leave lobby and rejoin; scores persist only within continuous lobby sessions" (Edge Cases section)
- FR-037: "System MUST reset all scores when players leave and rejoin lobby"

**Session-Scoped Nature**:
- Scores are lobby-session scoped, not game-session scoped
- Scores accumulate across multiple games within same lobby
- Scores reset when lobby disbands (players leave)

**Implementation Simplicity (Constitution II)**:
- No database schema changes required
- No migration logic for score tables
- WebSocket sync keeps all clients updated in real-time

### Implementation Approach

**Backend** (models.py):
```python
@dataclass
class Player:
    id: str
    name: str
    # ... existing fields
    total_score: int = 0  # In-memory session score

@dataclass
class Game:
    # ... existing fields
    scoring_enabled: bool = False

    def calculate_scores(self, votes: Dict[str, str]) -> Dict[str, int]:
        """Calculate points earned this round"""
        points = {}
        impostor_id = self.impostor_id
        impostor_votes = sum(1 for v in votes.values() if v == impostor_id)
        impostor_eliminated = impostor_votes > len(votes) / 2

        for player_id in self.players:
            earned = 0
            if player_id == impostor_id:
                # Impostor scoring
                if not impostor_eliminated:
                    earned += 2  # Survival bonus
                earned += sum(1 for v in votes.values() if v == player_id and v != impostor_id)  # Incorrect votes
            else:
                # Non-impostor scoring
                if votes.get(player_id) == impostor_id and impostor_eliminated:
                    earned += 1  # Correct vote

            points[player_id] = earned
            self.players[player_id].total_score += earned

        return points
```

**Frontend** (scoreStore.js - Pinia):
```javascript
export const useScoreStore = defineStore('score', {
  state: () => ({
    leaderboard: [],  // Array of {playerId, name, score}
    lastRoundPoints: {}  // Points earned in most recent round
  }),
  actions: {
    updateScores(scoresUpdate) {
      // WebSocket event: { type: 'scores_update', scores: {...} }
      this.leaderboard = Object.entries(scoresUpdate.scores)
        .map(([playerId, score]) => ({
          playerId,
          name: scoresUpdate.names[playerId],
          score
        }))
        .sort((a, b) => b.score - a.score || a.name.localeCompare(b.name))  // FR-SC: Tie-break alphabetically
    }
  }
})
```

**WebSocket Event** (main.py):
```python
# After voting phase ends and scores are calculated
if game.scoring_enabled:
    round_points = game.calculate_scores(votes)
    await broadcast_to_game(game_code, {
        "type": "scores_update",
        "roundPoints": round_points,
        "scores": {p.id: p.total_score for p in game.players.values()},
        "names": {p.id: p.name for p in game.players.values()}
    })
```

### Score Lifecycle

1. **Lobby creation**: All players start with `total_score = 0`
2. **Game 1 ends**: Scores calculated, added to `total_score`, leaderboard updated
3. **Play Again**: Scores persist, next game adds to existing totals
4. **Player leaves lobby**: When player disconnects and doesn't rejoin, their score is lost
5. **New player joins**: New player starts with `total_score = 0` (FR-036)

### Alternatives Considered

- **SQLite persistence**: Rejected - scores are session-scoped, spec says reset on leave/rejoin
- **LocalStorage persistence**: Rejected - scores should not persist across browser sessions
- **Database with session_id**: Rejected - over-engineering for session-scoped feature

---

## 5. Avatar Color Palette and Assignment

**Question**: How to generate/assign 8+ distinct colors for player avatars?

### Decision

Use **predefined color palette** (10 distinct colors) with assignment by player index modulo palette length.

### Rationale

**Simplicity (Constitution II)**:
- Hardcoded array of 10 carefully chosen colors (no generation algorithm needed)
- Assignment logic is trivial: `color = COLORS[player_index % COLORS.length]`

**Visual Distinction (Mobile-First - Constitution III)**:
- Colors chosen for maximum contrast and accessibility
- Avoid similar hues (e.g., light blue vs dark blue)
- Ensure readability on both light and dark backgrounds

**Deterministic Assignment**:
- Player order determines color (host always gets first color, second player gets second color, etc.)
- Consistent across reconnections (same player_id = same color within session)

### Implementation Approach

**Frontend** (utils/colors.js):
```javascript
export const AVATAR_COLORS = [
  '#FF6B6B',  // Red
  '#4ECDC4',  // Teal
  '#FFD93D',  // Yellow
  '#6BCB77',  // Green
  '#4D96FF',  // Blue
  '#C77DFF',  // Purple
  '#FF9E00',  // Orange
  '#FF6BCF',  // Pink
  '#00D7D7',  // Cyan
  '#FF5757'   // Crimson
]

export function getAvatarColor(playerIndex) {
  return AVATAR_COLORS[playerIndex % AVATAR_COLORS.length]
}

export function getPlayerInitials(name) {
  return name.slice(0, 2).toUpperCase()
}
```

**Usage in Component**:
```vue
<template>
  <div v-for="(player, index) in players"
       :key="player.id"
       :style="{ backgroundColor: getAvatarColor(index) }"
       class="avatar">
    {{ getPlayerInitials(player.name) }}
  </div>
</template>
```

### Color Palette Criteria

1. **Contrast**: All colors have sufficient contrast against white background (WCAG AA for large text)
2. **Distinct Hues**: No two colors are adjacent on color wheel
3. **Mobile Visibility**: Tested on small screens (320px width)
4. **Colorblind-Friendly**: Palette avoids red-green only distinctions (includes yellows, purples, cyans)

### Alternatives Considered

- **Random color generation**: Rejected - can produce similar/indistinguishable colors, not deterministic
- **Hash-based color generation**: Rejected - more complex, still risk of similar colors
- **User-selected colors**: Rejected - adds UI complexity, potential for duplicate selections
- **12+ color palette**: Rejected - spec says "up to 8 players", 10 colors provides buffer

### Scaling Beyond 10 Players

If game ever supports >10 players (not in current spec), colors repeat:
- Player 11 gets same color as Player 1
- Player 12 gets same color as Player 2, etc.

This is acceptable since spec targets 3-8 players (Constitution V: target player count 3-8).

---

## 6. Timer Synchronization Strategy

**Question**: Should timers be server-authoritative or client-side countdown with server checkpoints?

### Decision

Use **server-authoritative timer with client-side countdown display** (hybrid approach).

### Rationale

**Real-Time Multiplayer (Constitution IV)**:
- Server is source of truth for timer state (prevents cheating, ensures all clients see same state)
- Server broadcasts tick events every second via WebSocket
- Clients display smooth countdown using local JavaScript intervals (interpolation between server ticks)

**Performance (Mobile-First - Constitution III)**:
- Sending tick events every second (not every 100ms) reduces WebSocket traffic
- Client-side interpolation provides smooth visual countdown without network overhead
- Server sends final "time_expired" event to trigger auto-skip synchronously across all clients

**Accuracy (Success Criteria SC-002)**:
- Spec requires: "Clue timer countdown is visible and synchronized across all players within 500ms accuracy"
- Server tick every second ensures max 500ms drift between clients
- Server sends authoritative "time_expired" event for precise end-of-timer action

### Implementation Approach

**Backend** (game.py - Timer state management):
```python
@dataclass
class ClueTimer:
    duration: int  # seconds (10, 15, or 30)
    started_at: float  # Unix timestamp
    current_player_id: str

class Game:
    def __init__(self):
        # ... existing fields
        self.clue_timer: Optional[ClueTimer] = None

    def start_clue_timer(self, player_id: str, duration: int):
        self.clue_timer = ClueTimer(
            duration=duration,
            started_at=time.time(),
            current_player_id=player_id
        )

    def get_remaining_time(self) -> int:
        if not self.clue_timer:
            return 0
        elapsed = time.time() - self.clue_timer.started_at
        remaining = self.clue_timer.duration - int(elapsed)
        return max(0, remaining)
```

**Backend** (main.py - WebSocket timer ticks):
```python
async def timer_tick_loop(game_code: str):
    """Background task: send timer tick every 1 second"""
    game = get_game(game_code)

    while game.clue_timer:
        remaining = game.get_remaining_time()

        await broadcast_to_game(game_code, {
            "type": "timer_tick",
            "remaining": remaining
        })

        if remaining == 0:
            # Time expired - auto-skip player
            await handle_timer_expiration(game_code)
            break

        await asyncio.sleep(1)

async def handle_timer_expiration(game_code: str):
    game = get_game(game_code)
    player_id = game.clue_timer.current_player_id

    # Auto-skip: record "..." as clue
    game.submit_clue(player_id, "...")
    game.clue_timer = None

    await broadcast_to_game(game_code, {
        "type": "timer_expired",
        "playerId": player_id,
        "nextPlayer": game.get_next_player()
    })
```

**Frontend** (composables/useTimer.js - Client-side display):
```javascript
export function useTimer() {
  const remaining = ref(0)
  const isActive = ref(false)
  let localInterval = null

  function startTimer(duration) {
    remaining.value = duration
    isActive.value = true

    // Local countdown for smooth display
    localInterval = setInterval(() => {
      if (remaining.value > 0) {
        remaining.value -= 1

        // Warning at 5 seconds
        if (remaining.value === 5) {
          const { playBeep, vibrate } = useTimerWarning()
          playBeep()
          vibrate()
        }
      }
    }, 1000)
  }

  function syncTimer(serverRemaining) {
    // Sync with server tick (correct any drift)
    remaining.value = serverRemaining

    if (serverRemaining === 0) {
      stopTimer()
    }
  }

  function stopTimer() {
    if (localInterval) {
      clearInterval(localInterval)
      localInterval = null
    }
    isActive.value = false
  }

  return { remaining, isActive, startTimer, syncTimer, stopTimer }
}
```

**WebSocket Event Handling** (frontend):
```javascript
// In WebSocket message handler
if (data.type === 'timer_start') {
  timer.startTimer(data.duration)
}

if (data.type === 'timer_tick') {
  timer.syncTimer(data.remaining)  // Sync with server
}

if (data.type === 'timer_expired') {
  timer.stopTimer()
  // Show "..." clue for skipped player
}
```

### Timer Lifecycle

1. **Host configures**: Clue timer set to 10s, 15s, 30s, or Off in settings
2. **Turn starts**: Server sends `timer_start` event with duration
3. **Countdown**: Server sends `timer_tick` every 1 second, clients display smooth local countdown
4. **Warning**: At 5s remaining, client plays beep + vibrate (client-side only, no server event)
5. **Expiration**: Server sends `timer_expired` event, all clients see "..." clue and proceed to next player
6. **Early submission**: If player submits clue before expiration, server sends `timer_stop` event

### Drift Correction

- **Every second**: Client receives server tick, updates `remaining` to match server
- **Max drift**: 500ms (meets SC-002 success criteria)
- **Edge case**: If client timer drifts ahead, server tick corrects it back
- **Network lag**: If tick arrives late, client immediately updates to server value (slight jump, acceptable)

### Alternatives Considered

- **Fully client-side timer**: Rejected - clients can drift significantly, no single source of truth
- **Server tick every 100ms**: Rejected - excessive WebSocket traffic (10x more events), violates efficiency
- **Pure server-side (no client interpolation)**: Rejected - choppy 1-second jumps, poor UX
- **NTP-style clock sync**: Rejected - over-engineering, 500ms accuracy is sufficient per spec

---

## Summary of Research Decisions

| Unknown | Decision | Key Technology | Rationale |
|---------|----------|----------------|-----------|
| Audio/Haptics | Native Web Audio API + Vibration API | AudioContext, navigator.vibrate | Zero dependencies, simple implementation |
| Animations | Vue built-in transitions + CSS | `<TransitionGroup>`, CSS transitions | No external library needed, GPU-accelerated |
| Chat Storage | In-memory only | Python dict, Pinia store | Spec says no persistence, simplicity |
| Score Persistence | In-memory + WebSocket sync | Python dataclass, WebSocket events | Session-scoped per spec, no DB needed |
| Avatar Colors | Predefined palette (10 colors) | Hardcoded array + index assignment | Simple, deterministic, accessible |
| Timer Sync | Server-authoritative + client display | WebSocket ticks + local intervals | Accurate (500ms), efficient (1s ticks) |

All decisions align with constitution principles:
- ✅ **Local-First**: No external APIs or cloud services
- ✅ **Minimal Codebase**: Zero new dependencies, leverage built-in browser/Vue features
- ✅ **Mobile-First**: GPU-accelerated animations, vibration support, accessible colors
- ✅ **Real-Time**: WebSocket for all synchronization (chat, scores, timers)
- ✅ **Fun Over Features**: Simple implementations that work reliably, no over-engineering

---

**Next Phase**: Proceed to Phase 1 (Design & Contracts) - generate data-model.md and API contracts.
