# Data Model: Enhanced Game Experience

**Feature**: 002-game-enhancements | **Phase**: 1 - Design | **Date**: 2026-02-06

This document defines all entities, fields, relationships, validation rules, and state transitions for the game enhancements feature.

---

## Entity Overview

### Extensions to MVP Entities

These entities extend the core MVP (spec 001):

1. **Game** - Extended with settings, timers, scoring
2. **Player** - Extended with avatar, ready status, scores

### New Entities

These entities are introduced in this feature:

3. **GameSettings** - Host-configured game parameters
4. **ClueTimer** - Countdown timer state
5. **ChatMessage** - Lobby chat message
6. **EmojiReaction** - Temporary visual reaction
7. **ScoreRecord** - Round scoring details

---

## 1. Game (Extended from MVP)

**Purpose**: Core game state extended with settings, timers, and multi-round support.

### Fields

| Field | Type | Required | Default | Validation | Description |
|-------|------|----------|---------|------------|-------------|
| `code` | `str` | Yes | - | 4-6 uppercase chars | Game join code (inherited from MVP) |
| `host_id` | `str` | Yes | - | Valid player_id | Host player ID (inherited from MVP) |
| `players` | `Dict[str, Player]` | Yes | `{}` | 3-8 players | Player dictionary (inherited from MVP) |
| `state` | `str` | Yes | `"lobby"` | Enum: lobby, playing, voting, reveal | Game phase (inherited from MVP) |
| `secret_word` | `str` | No | `None` | Must be from selected category | The word non-impostors see (inherited from MVP) |
| `impostor_id` | `str` | No | `None` | Valid player_id | The impostor player (inherited from MVP) |
| `clues` | `List[Clue]` | Yes | `[]` | - | All submitted clues (inherited from MVP) |
| **`settings`** | **`GameSettings`** | **Yes** | **default settings** | **Valid GameSettings object** | **Host-configured game parameters (NEW)** |
| **`current_round`** | **`int`** | **Yes** | **`1`** | **1-3** | **Current clue round number (NEW)** |
| **`total_rounds`** | **`int`** | **Yes** | **`1`** | **1-3** | **Total clue rounds configured (NEW)** |
| **`clue_timer`** | **`Optional[ClueTimer]`** | **No** | **`None`** | **Valid ClueTimer or None** | **Active timer state (NEW)** |
| **`chat_messages`** | **`List[ChatMessage]`** | **Yes** | **`[]`** | **Max 100 messages** | **In-memory chat history (NEW)** |

### Relationships

- **Game → GameSettings**: 1-to-1 (each game has one settings object)
- **Game → ClueTimer**: 0-to-1 (timer exists only during clue phase)
- **Game → ChatMessage**: 1-to-many (game has list of chat messages)
- **Game → Player**: 1-to-many (game has 3-8 players)

### Validation Rules

- **FR-063**: `total_rounds` must be 1, 2, or 3
- **FR-064**: `secret_word` and `impostor_id` must remain constant across all rounds in a game
- **FR-065**: Clue validation must check against clues from all rounds (not just current round)
- **FR-067**: When "Play Again" is triggered, clue validation state resets (new game instance)

### State Transitions

```
lobby → playing (round 1)
playing (round N) → playing (round N+1)  [if current_round < total_rounds]
playing (final round) → voting
voting → reveal
reveal → lobby (Play Again) OR end (Exit)
```

**Multi-Round Logic**:
- After each round's clue phase, if `current_round < total_rounds`, increment `current_round` and return to clue phase
- Only proceed to voting after `current_round == total_rounds`

---

## 2. Player (Extended from MVP)

**Purpose**: Player entity extended with avatar, ready status, and scoring.

### Fields

| Field | Type | Required | Default | Validation | Description |
|-------|------|----------|---------|------------|-------------|
| `id` | `str` | Yes | - | UUID | Unique player identifier (inherited from MVP) |
| `name` | `str` | Yes | - | 1-20 chars | Player display name (inherited from MVP) |
| `is_connected` | `bool` | Yes | `True` | - | Connection status (inherited from MVP) |
| **`avatar_color`** | **`str`** | **Yes** | **auto-assigned** | **Valid hex color (#RRGGBB)** | **Avatar background color (NEW)** |
| **`ready_status`** | **`bool`** | **Yes** | **`False`** | **- ** | **Ready indicator in lobby (NEW)** |
| **`total_score`** | **`int`** | **Yes** | **`0`** | **>= 0** | **Cumulative score across games in session (NEW)** |

### Relationships

- **Player → Game**: many-to-1 (player belongs to one game at a time)
- **Player → ChatMessage**: 1-to-many (player sends multiple chat messages)
- **Player → EmojiReaction**: 1-to-many (player sends multiple emoji reactions)

### Validation Rules

- **FR-040**: `avatar_color` must be one of 10 predefined colors from palette
- **FR-039**: Player initials derived from first 2 characters of `name` (uppercase)
- **FR-036**: New players joining lobby must start with `total_score = 0`
- **FR-037**: `total_score` resets to `0` when player leaves and rejoins lobby

### Avatar Color Assignment

```python
AVATAR_COLORS = [
    '#FF6B6B', '#4ECDC4', '#FFD93D', '#6BCB77', '#4D96FF',
    '#C77DFF', '#FF9E00', '#FF6BCF', '#00D7D7', '#FF5757'
]

def assign_avatar_color(player_index: int) -> str:
    return AVATAR_COLORS[player_index % len(AVATAR_COLORS)]
```

**Assignment**: Color assigned by player join order (first player = color 0, second = color 1, etc.)

---

## 3. GameSettings (New Entity)

**Purpose**: Host-configured game parameters that control gameplay mechanics.

### Fields

| Field | Type | Required | Default | Validation | Description |
|-------|------|----------|---------|------------|-------------|
| `category` | `str` | Yes | `"Food"` | Enum: Food, Animals, Movies, Objects, Sports, Custom | Word category selection |
| `custom_words` | `List[str]` | No | `None` | Min 10 words if category="Custom" | Custom word list (only used if category="Custom") |
| `clue_rounds` | `int` | Yes | `1` | 1, 2, or 3 | Number of clue rounds per game |
| `clue_timer` | `str` | Yes | `"Off"` | Enum: Off, 10s, 15s, 30s | Clue time limit |
| `vote_timer` | `str` | Yes | `"60s"` | Enum: 30s, 60s, 90s, Unlimited | Vote time limit |
| `scoring_enabled` | `bool` | Yes | `False` | - | Enable/disable scoring system |

### Relationships

- **GameSettings → Game**: many-to-1 (settings belong to one game)

### Validation Rules

- **FR-001**: Settings panel accessible only to host (validated on backend)
- **FR-002**: `category` must be one of 6 valid options
- **FR-003**: `clue_rounds` must be 1, 2, or 3
- **FR-004**: `clue_timer` must be one of 4 valid options
- **FR-005**: `vote_timer` must be one of 4 valid options
- **FR-008**: If `category == "Custom"`, `custom_words` must have at least 10 words
- **FR-009**: Non-host players cannot modify settings (backend validation)

### Default Settings

```python
DEFAULT_SETTINGS = GameSettings(
    category="Food",
    custom_words=None,
    clue_rounds=1,
    clue_timer="Off",
    vote_timer="60s",
    scoring_enabled=False
)
```

---

## 4. ClueTimer (New Entity)

**Purpose**: Server-authoritative countdown timer state for clue phase.

### Fields

| Field | Type | Required | Default | Validation | Description |
|-------|------|----------|---------|------------|-------------|
| `duration` | `int` | Yes | - | 10, 15, or 30 seconds | Total timer duration in seconds |
| `started_at` | `float` | Yes | - | Unix timestamp | When timer started (server time) |
| `current_player_id` | `str` | Yes | - | Valid player_id | Player whose turn is being timed |

### Relationships

- **ClueTimer → Game**: many-to-1 (timer belongs to one game)
- **ClueTimer → Player**: many-to-1 (timer tracks one player's turn)

### Computed Fields

```python
def get_remaining_time(self) -> int:
    """Calculate remaining seconds"""
    elapsed = time.time() - self.started_at
    remaining = self.duration - int(elapsed)
    return max(0, remaining)
```

### Validation Rules

- **FR-010**: Timer only displayed when `game.settings.clue_timer != "Off"`
- **FR-013**: When remaining time reaches 0, auto-skip player with "..." clue
- **FR-014**: Timer stops immediately when player submits valid clue
- **FR-016**: Server sends tick events every 1 second for client synchronization

### State Lifecycle

```
1. Created: When player's turn starts and clue_timer != "Off"
2. Active: Server sends tick events every 1 second
3. Warning: At 5 seconds remaining, clients play beep + vibrate (client-side only)
4. Expired: At 0 seconds, server auto-skips player and destroys timer
5. Stopped: If player submits clue early, timer destroyed
```

---

## 5. ChatMessage (New Entity)

**Purpose**: In-memory lobby chat message.

### Fields

| Field | Type | Required | Default | Validation | Description |
|-------|------|----------|---------|------------|-------------|
| `player_id` | `str` | Yes | - | Valid player_id | Sender's player ID |
| `player_name` | `str` | Yes | - | - | Sender's display name (for display) |
| `content` | `str` | Yes | - | 1-200 characters | Message text |
| `timestamp` | `float` | Yes | - | Unix timestamp | When message was sent |

### Relationships

- **ChatMessage → Player**: many-to-1 (message sent by one player)
- **ChatMessage → Game**: many-to-1 (message belongs to one game's lobby)

### Validation Rules

- **FR-053**: `content` must be 1-200 characters (enforced by truncation: `content[:200]`)
- **Edge Case**: No rate limiting (per spec assumptions)
- **Edge Case**: Messages not persisted to SQLite (in-memory only)

### Storage Strategy

```python
class Game:
    def __init__(self):
        self.chat_messages: List[ChatMessage] = []  # In-memory only

    def add_chat_message(self, player_id: str, content: str):
        msg = ChatMessage(
            player_id=player_id,
            player_name=self.players[player_id].name,
            content=content[:200],  # Enforce limit
            timestamp=time.time()
        )
        self.chat_messages.append(msg)
        if len(self.chat_messages) > 100:
            self.chat_messages.pop(0)  # Keep last 100 only
        return msg
```

**Lifecycle**: Messages exist only in memory. When game/lobby ends, messages are discarded.

---

## 6. EmojiReaction (New Entity)

**Purpose**: Temporary visual emoji reaction displayed near player avatar.

### Fields

| Field | Type | Required | Default | Validation | Description |
|-------|------|----------|---------|------------|-------------|
| `player_id` | `str` | Yes | - | Valid player_id | Player who sent reaction |
| `emoji` | `str` | Yes | - | One of 6+ supported emojis | Emoji character (e.g., "👍", "😂", "❤️") |
| `timestamp` | `float` | Yes | - | Unix timestamp | When reaction was sent |

### Relationships

- **EmojiReaction → Player**: many-to-1 (reaction sent by one player)
- **EmojiReaction → Game**: many-to-1 (reaction belongs to one game's lobby)

### Validation Rules

- **FR-046**: `emoji` must be one of at least 6 supported emoji options
- **FR-047**: Reaction displayed for 3 seconds before fading
- **FR-048**: Multiple simultaneous reactions stack vertically near avatar

### Supported Emojis

```python
SUPPORTED_EMOJIS = ['👍', '😂', '❤️', '🤔', '🎉', '😎']
```

### Frontend Display Logic

```javascript
// EmojiReaction component lifecycle
1. Receive WebSocket event: { type: 'emoji_reaction', playerId, emoji }
2. Display emoji near player's avatar
3. Apply fade-out CSS transition over 3 seconds
4. Remove from DOM after 3 seconds
```

**Note**: Reactions are ephemeral (fire-and-forget). Not stored in backend after broadcast.

---

## 7. ScoreRecord (New Entity)

**Purpose**: Per-round scoring details for reveal screen.

### Fields

| Field | Type | Required | Default | Validation | Description |
|-------|------|----------|---------|------------|-------------|
| `player_id` | `str` | Yes | - | Valid player_id | Player receiving points |
| `points_earned` | `int` | Yes | - | >= 0 | Points earned this round |
| `total_score` | `int` | Yes | - | >= 0 | Cumulative score after this round |
| `reason` | `str` | Yes | - | - | Why points were earned (e.g., "Voted correctly", "Survived as impostor") |

### Relationships

- **ScoreRecord → Player**: many-to-1 (score belongs to one player)
- **ScoreRecord → Game**: many-to-1 (score calculated for one game round)

### Scoring Rules (from FR-030 to FR-032)

**Non-Impostor Scoring**:
- **+1 point**: Voted for impostor AND impostor was eliminated (majority vote)

**Impostor Scoring**:
- **+2 points**: Survived the voting phase (not eliminated)
- **+1 point per incorrect vote**: For each non-impostor who voted for the impostor (but impostor survived)

**Example Calculation** (6 players, Player 3 is impostor):
```
Votes: {P1: P3, P2: P3, P3: P1, P4: P5, P5: P3, P6: P3}

P3 votes: 4/6 (majority) → P3 eliminated

Scores:
- P1: +1 (voted correctly)
- P2: +1 (voted correctly)
- P3: +0 (eliminated, no survival bonus)
- P4: +0 (voted incorrectly)
- P5: +1 (voted correctly)
- P6: +1 (voted correctly)
```

### Leaderboard Sorting (from Edge Case)

```python
def get_leaderboard(players: Dict[str, Player]) -> List[Player]:
    """Sort by score descending, then name ascending (alphabetical tie-break)"""
    return sorted(
        players.values(),
        key=lambda p: (-p.total_score, p.name)  # Negative score for descending, name for ascending
    )
```

---

## 8. WordCategory (Extended from MVP)

**Purpose**: Expanded word lists with at least 50 words per category.

### Fields

| Field | Type | Required | Default | Validation | Description |
|-------|------|----------|---------|------------|-------------|
| `name` | `str` | Yes | - | Food, Animals, Movies, Objects, Sports | Category name |
| `words` | `List[str]` | Yes | - | Min 50 words | List of secret words |
| `helper_clues` | `Dict[str, List[str]]` | Yes | - | 5 helper clues per word | Helper clues for impostor (if first turn) |

### Categories and Requirements

| Category | Min Words | Example Words | Helper Clues |
|----------|-----------|---------------|--------------|
| Food | 50 | pizza, sushi, burger, taco, pasta, ... | 5 per word |
| Animals | 50 | dog, cat, elephant, dolphin, penguin, ... | 5 per word |
| Movies | 50 | inception, avatar, titanic, jaws, frozen, ... | 5 per word |
| Objects | 50 | chair, phone, umbrella, clock, mirror, ... | 5 per word |
| Sports | 50 | soccer, tennis, swimming, basketball, hockey, ... | 5 per word |
| Custom | 10+ | (user-provided) | No helper clues |

### Validation Rules

- **FR-054 to FR-058**: Each category must have at least 50 words
- **FR-059 to FR-061**: Specific example words listed in spec must be included
- **FR-062**: All categories except Custom must provide 5 helper clues per word
- **FR-008**: Custom category requires at least 10 words from user

### Helper Clue Structure

```python
WORD_CATEGORIES = {
    "Food": {
        "pizza": ["Italian", "cheese", "tomato", "slices", "delivery"],
        "sushi": ["Japanese", "fish", "rice", "raw", "rolls"],
        # ... 48+ more words
    },
    "Movies": {
        "inception": ["dream", "DiCaprio", "sci-fi", "layers", "Nolan"],
        "avatar": ["blue", "aliens", "Cameron", "Pandora", "3D"],
        # ... 48+ more words
    },
    # ... other categories
}
```

---

## 9. ClueHistory (Computed from Game.clues)

**Purpose**: Chronological display of all clues during voting phase.

**Note**: ClueHistory is not a separate stored entity—it is a computed view derived from `Game.clues` list.

### Display Structure

```python
@dataclass
class ClueHistoryEntry:
    player_name: str
    clue_text: str
    round_number: int  # 1, 2, or 3

def get_clue_history(game: Game) -> List[ClueHistoryEntry]:
    """Generate clue history for display during voting"""
    history = []
    for clue in game.clues:
        history.append(ClueHistoryEntry(
            player_name=game.players[clue.player_id].name,
            clue_text=clue.text,
            round_number=clue.round_number
        ))
    return history
```

### Validation Rules

- **FR-023**: All clues from all rounds must be displayed during voting
- **FR-027**: Clues separated by round headers (Round 1, Round 2, Round 3) in multi-round games
- **FR-028**: Clues displayed in chronological order (oldest to newest)
- **FR-025**: History must be scrollable when content exceeds screen height

### Frontend Display

```vue
<template>
  <div class="clue-history">
    <div v-for="round in [1, 2, 3]" :key="round">
      <h3 v-if="hasCluesForRound(round)">Round {{ round }}</h3>
      <div v-for="clue in getCluesForRound(round)" :key="clue.id" class="clue-entry">
        <strong>{{ clue.playerName }}:</strong> {{ clue.text }}
      </div>
    </div>
  </div>
</template>
```

---

## 10. Leaderboard (Computed from Player.total_score)

**Purpose**: Ranked display of players by score in lobby.

**Note**: Leaderboard is not a separate stored entity—it is a computed view sorted from `Player.total_score` values.

### Computation

```python
def get_leaderboard(game: Game) -> List[Dict[str, Any]]:
    """Generate leaderboard data for lobby display"""
    sorted_players = sorted(
        game.players.values(),
        key=lambda p: (-p.total_score, p.name)  # Score descending, name ascending
    )

    return [
        {
            "rank": idx + 1,
            "playerId": player.id,
            "name": player.name,
            "score": player.total_score,
            "avatarColor": player.avatar_color
        }
        for idx, player in enumerate(sorted_players)
    ]
```

### Validation Rules

- **FR-035**: Leaderboard displayed in lobby when `game.settings.scoring_enabled == True`
- **FR-038**: Leaderboard hidden when `game.settings.scoring_enabled == False`
- **Edge Case**: Players with identical scores sorted alphabetically by name

---

## Entity Relationship Diagram

```
Game (extended)
├── settings: GameSettings (1-to-1)
├── clue_timer: ClueTimer (0-to-1)
├── chat_messages: List[ChatMessage] (1-to-many)
├── players: Dict[Player] (1-to-many, inherited from MVP)
└── clues: List[Clue] (1-to-many, inherited from MVP)

Player (extended)
├── avatar_color: str (assigned from palette)
├── ready_status: bool (lobby only)
└── total_score: int (session-scoped)

ClueTimer
└── current_player_id: str (references Player)

ChatMessage
└── player_id: str (references Player)

EmojiReaction
└── player_id: str (references Player)

ScoreRecord (ephemeral, computed per round)
└── player_id: str (references Player)

ClueHistory (computed from Game.clues)
└── derived from Clue entities

Leaderboard (computed from Player.total_score)
└── derived from Player entities
```

---

## Data Persistence Strategy

| Entity | Storage | Persistence | Lifecycle |
|--------|---------|-------------|-----------|
| Game | SQLite | Yes | Until game ends or all players leave |
| Player | SQLite | Yes | Until player leaves game |
| GameSettings | SQLite (as part of Game) | Yes | Until game ends |
| ClueTimer | In-memory | No | Destroyed when timer expires or player submits clue |
| ChatMessage | In-memory | No | Lost when lobby/game ends |
| EmojiReaction | Ephemeral (broadcast only) | No | Displayed for 3 seconds, then discarded |
| ScoreRecord | In-memory (Player.total_score updated) | No | Scores persist in Player entity during session |
| ClueHistory | Computed | N/A | Derived from Game.clues (which are persisted) |
| Leaderboard | Computed | N/A | Derived from Player.total_score |

**Rationale**:
- **SQLite**: Used for game state requiring reconnection support (Game, Player, GameSettings)
- **In-Memory**: Used for ephemeral data (chat, timers) per spec assumptions
- **Computed**: Used for display-only views (leaderboard, clue history)

---

## State Transition Diagram (Multi-Round Game)

```
[Lobby]
   ↓ (Host clicks "Start Game" with settings.clue_rounds = 3)
[Playing - Round 1]
   ↓ (All clues submitted)
[Playing - Round 2]
   ↓ (All clues submitted)
[Playing - Round 3]
   ↓ (All clues submitted, current_round == total_rounds)
[Voting]
   ↓ (All votes submitted OR vote timer expires)
[Reveal]
   ↓ (User action: "Play Again" OR "Exit")
[Lobby] OR [End]
```

**Timer Integration**:
- During each "Playing - Round N" phase, if `settings.clue_timer != "Off"`, ClueTimer is created for each player's turn
- Timer auto-skips player if time expires (submit "..." clue automatically)

---

**Next Phase**: Proceed to generate API contracts (contracts/) and quickstart.md.
