# Scoring Events

WebSocket events for scoring system and leaderboard updates.

---

## Server → Client

### `scores_update`

Broadcast score updates after a game ends (when scoring is enabled).

**Trigger**: After voting phase ends and `game.settings.scoringEnabled == true`

**Payload**:
```json
{
  "type": "scores_update",
  "roundPoints": {
    "alice_123": 1,
    "bob_456": 0,
    "carol_789": 1,
    "dave_012": 0,
    "eve_345": 2,
    "frank_678": 1
  },
  "totalScores": {
    "alice_123": 3,
    "bob_456": 2,
    "carol_789": 4,
    "dave_012": 1,
    "eve_345": 2,
    "frank_678": 3
  },
  "playerNames": {
    "alice_123": "Alice",
    "bob_456": "Bob",
    "carol_789": "Carol",
    "dave_012": "Dave",
    "eve_345": "Eve",
    "frank_678": "Frank"
  },
  "impostorId": "eve_345",
  "impostorEliminated": false
}
```

**Fields**:
| Field | Type | Description |
|-------|------|-------------|
| `roundPoints` | `object` | Points earned this round per player |
| `totalScores` | `object` | Cumulative scores after this round |
| `playerNames` | `object` | Player ID → name mapping (for display) |
| `impostorId` | `string` | Who was the impostor (for context) |
| `impostorEliminated` | `boolean` | Whether impostor was voted out |

**Frontend Action**:
- Display points earned per player on reveal screen (FR-033)
- Update cumulative scores in scoreStore
- Trigger leaderboard recalculation
- Animate score changes (e.g., "+1" pop-up per player)

**Success Criteria**: SC-007 - Leaderboard updates within 1 second after game ends

---

### `leaderboard_update`

Broadcast updated leaderboard after scores change.

**Trigger**: Automatically after `scores_update` event

**Payload**:
```json
{
  "type": "leaderboard_update",
  "leaderboard": [
    {
      "rank": 1,
      "playerId": "carol_789",
      "name": "Carol",
      "score": 4,
      "avatarColor": "#FFD93D"
    },
    {
      "rank": 2,
      "playerId": "alice_123",
      "name": "Alice",
      "score": 3,
      "avatarColor": "#FF6B6B"
    },
    {
      "rank": 3,
      "playerId": "frank_678",
      "name": "Frank",
      "score": 3,
      "avatarColor": "#FF9E00"
    },
    {
      "rank": 4,
      "playerId": "bob_456",
      "name": "Bob",
      "score": 2,
      "avatarColor": "#4ECDC4"
    },
    {
      "rank": 5,
      "playerId": "eve_345",
      "name": "Eve",
      "score": 2,
      "avatarColor": "#4D96FF"
    },
    {
      "rank": 6,
      "playerId": "dave_012",
      "name": "Dave",
      "score": 1,
      "avatarColor": "#6BCB77"
    }
  ]
}
```

**Leaderboard Entry Fields**:
| Field | Type | Description |
|-------|------|-------------|
| `rank` | `number` | Player's rank (1-indexed) |
| `playerId` | `string` | Player ID |
| `name` | `string` | Player display name |
| `score` | `number` | Total score |
| `avatarColor` | `string` | Avatar background color (for display) |

**Sorting Rules** (Edge Case from spec):
- Primary: Score descending (highest first)
- Tie-breaker: Name ascending (alphabetical)

**Example**: Carol (4 pts) > Alice (3 pts) > Frank (3 pts, alphabetically after Alice)

**Frontend Action**:
- Display leaderboard in lobby (FR-035)
- Highlight current player's position
- Animate rank changes (slide up/down)

---

## Scoring Calculation Rules

### Non-Impostor Scoring

**+1 point**: Voted for impostor AND impostor was eliminated (majority vote)

```python
for player_id in non_impostor_ids:
    if votes[player_id] == impostor_id and impostor_eliminated:
        points[player_id] += 1
```

**Example** (6 players, Player E is impostor):
- Votes: {A: E, B: E, C: E, D: A, E: A, F: E}
- E votes: 4/6 (majority) → E eliminated
- A, B, C, F each earn +1 point
- D and E earn 0 points

---

### Impostor Scoring

**+2 points**: Survived the voting phase (not eliminated)

```python
if not impostor_eliminated:
    points[impostor_id] += 2
```

**+1 point per incorrect vote**: For each player who voted for impostor but impostor survived

```python
if not impostor_eliminated:
    incorrect_votes = sum(1 for v in votes.values() if v == impostor_id)
    points[impostor_id] += incorrect_votes
```

**Example** (6 players, Player E is impostor):
- Votes: {A: E, B: C, C: E, D: A, E: A, F: D}
- E votes: 2/6 (not majority) → E survives
- E earns: +2 (survival) + 2 (A and C voted for E) = +4 points

---

## Example Scoring Flow

**Scenario**: 6 players, Eve is impostor, scoring enabled

```
Game ends, votes submitted:
{
  "alice_123": "eve_345",    // Correct
  "bob_456": "carol_789",    // Incorrect
  "carol_789": "eve_345",    // Correct
  "dave_012": "alice_123",   // Incorrect
  "eve_345": "alice_123",    // Impostor's vote (ignored for scoring)
  "frank_678": "eve_345"     // Correct
}

Eve votes: 3/6 (not majority) → Eve survives

Points calculation:
- Alice: 0 (voted correctly but impostor survived)
- Bob: 0 (voted incorrectly)
- Carol: 0 (voted correctly but impostor survived)
- Dave: 0 (voted incorrectly)
- Eve (impostor): +2 (survival) + 3 (Alice, Carol, Frank voted for Eve) = +5
- Frank: 0 (voted correctly but impostor survived)

Server → All Clients:
{
  "type": "scores_update",
  "roundPoints": {
    "alice_123": 0,
    "bob_456": 0,
    "carol_789": 0,
    "dave_012": 0,
    "eve_345": 5,
    "frank_678": 0
  },
  "totalScores": {
    "alice_123": 3,
    "bob_456": 2,
    "carol_789": 4,
    "dave_012": 1,
    "eve_345": 7,  // Was 2, now 7
    "frank_678": 3
  },
  "playerNames": { ... },
  "impostorId": "eve_345",
  "impostorEliminated": false
}

Server → All Clients:
{
  "type": "leaderboard_update",
  "leaderboard": [
    { "rank": 1, "playerId": "eve_345", "name": "Eve", "score": 7 },
    { "rank": 2, "playerId": "carol_789", "name": "Carol", "score": 4 },
    { "rank": 3, "playerId": "alice_123", "name": "Alice", "score": 3 },
    { "rank": 4, "playerId": "frank_678", "name": "Frank", "score": 3 },
    { "rank": 5, "playerId": "bob_456", "name": "Bob", "score": 2 },
    { "rank": 6, "playerId": "dave_012", "name": "Dave", "score": 1 }
  ]
}
```

---

## Frontend Store Integration

```javascript
// scoreStore.js (Pinia)
export const useScoreStore = defineStore('score', {
  state: () => ({
    roundPoints: {},      // Points earned this round
    totalScores: {},      // Cumulative scores
    leaderboard: [],      // Ranked players
    scoringEnabled: false // From game settings
  }),

  getters: {
    getPlayerScore: (state) => (playerId) => {
      return state.totalScores[playerId] || 0
    },

    getPlayerRank: (state) => (playerId) => {
      const index = state.leaderboard.findIndex(p => p.playerId === playerId)
      return index >= 0 ? index + 1 : null
    }
  },

  actions: {
    updateScores(scoresData) {
      this.roundPoints = scoresData.roundPoints
      this.totalScores = scoresData.totalScores
    },

    updateLeaderboard(leaderboardData) {
      this.leaderboard = leaderboardData.leaderboard
    },

    resetScores() {
      this.roundPoints = {}
      this.totalScores = {}
      this.leaderboard = []
    }
  }
})

// WebSocket message handlers
if (data.type === 'scores_update') {
  const scoreStore = useScoreStore()
  scoreStore.updateScores(data)
}

if (data.type === 'leaderboard_update') {
  const scoreStore = useScoreStore()
  scoreStore.updateLeaderboard(data)
}
```

---

## Frontend Leaderboard Component

```vue
<!-- Leaderboard.vue -->
<template>
  <div v-if="scoringEnabled" class="leaderboard">
    <h2>Leaderboard</h2>
    <TransitionGroup name="rank" tag="div">
      <div
        v-for="player in leaderboard"
        :key="player.playerId"
        :class="['rank-item', { 'current-player': player.playerId === currentPlayerId }]"
      >
        <span class="rank">{{ player.rank }}</span>
        <div class="avatar" :style="{ backgroundColor: player.avatarColor }">
          {{ getInitials(player.name) }}
        </div>
        <span class="name">{{ player.name }}</span>
        <span class="score">{{ player.score }} pts</span>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useScoreStore } from '@/stores/scoreStore'
import { useGameStore } from '@/stores/gameStore'

const scoreStore = useScoreStore()
const gameStore = useGameStore()

const scoringEnabled = computed(() => scoreStore.scoringEnabled)
const leaderboard = computed(() => scoreStore.leaderboard)
const currentPlayerId = computed(() => gameStore.currentPlayerId)

function getInitials(name) {
  return name.slice(0, 2).toUpperCase()
}
</script>

<style scoped>
.rank-move {
  transition: all 0.5s ease;
}

.current-player {
  background-color: rgba(255, 215, 0, 0.2); /* Highlight current player */
}
</style>
```

---

## Edge Cases

**Scoring disabled**:
- No `scores_update` or `leaderboard_update` events sent
- FR-038: All scoring UI hidden
- Players' `total_score` remains at 0

**New player joins mid-session**:
- FR-036: New player starts with `total_score = 0`
- Leaderboard includes new player at bottom (rank last, score 0)

**Player disconnects before scoring**:
- Edge Case from spec: "Disconnected players do not earn points"
- If impostor disconnects before reveal, no survival points awarded
- Non-impostor disconnect: still earn points if they voted before disconnect

**Tied scores**:
- Edge Case: Players sorted alphabetically by name when scores equal
- Example: Alice (3 pts) ranks above Bob (3 pts)

**Score persistence**:
- Edge Case: "Scores reset when players leave lobby and rejoin"
- Scores persist only within continuous lobby session
- When all players leave and lobby ends, scores reset to 0

**Play Again with scoring**:
- Scores accumulate across multiple games in same session
- `roundPoints` resets for each game, `totalScores` accumulates

---

## Reveal Screen Integration

**Display on reveal screen** (when scoring enabled):

```vue
<template>
  <div class="reveal-screen">
    <!-- Impostor reveal (inherited from MVP) -->
    <h1>The impostor was... {{ impostorName }}!</h1>

    <!-- NEW: Scoring section (if enabled) -->
    <div v-if="scoringEnabled" class="scoring">
      <h2>Points Earned</h2>
      <div v-for="player in players" :key="player.id" class="player-score">
        <span>{{ player.name }}:</span>
        <span class="points-earned">+{{ roundPoints[player.id] || 0 }}</span>
        <span class="total-score">(Total: {{ totalScores[player.id] || 0 }})</span>
      </div>
    </div>

    <!-- Play Again / Exit buttons -->
    <button @click="playAgain">Play Again</button>
    <button @click="exitToLobby">Return to Lobby</button>
  </div>
</template>
```

---

## Success Criteria Validation

| Criteria | Implementation | Status |
|----------|----------------|--------|
| SC-007: Leaderboard updates within 1s | WebSocket broadcast after voting ends | ✓ |
| FR-030: Non-impostor +1 for correct vote | Implemented in scoring calculation | ✓ |
| FR-031: Impostor +2 for survival | Implemented in scoring calculation | ✓ |
| FR-032: Impostor +1 per incorrect vote | Implemented in scoring calculation | ✓ |
| FR-033: Display points on reveal screen | Reveal screen shows roundPoints + totalScores | ✓ |
| FR-034: Cumulative scores across games | Player.total_score persists in session | ✓ |
| FR-035: Leaderboard in lobby | Leaderboard component in lobby view | ✓ |
