# Chat and Emoji Events

WebSocket events for lobby chat messages and emoji reactions.

---

## Client → Server

### `chat_message`

Player sends a chat message in the lobby.

**Timing**: Only allowed when `game.state == "lobby"` (chat is lobby-only per spec)

**Payload**:
```json
{
  "type": "chat_message",
  "content": "Ready to play!"
}
```

**Field Validation**:
| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `content` | `string` | Yes | 1-200 characters (FR-053) |

**Backend Processing**:
```python
def handle_chat_message(player_id: str, content: str):
    # Enforce character limit (truncate if needed)
    content = content.strip()[:200]

    if len(content) == 0:
        return {"type": "error", "message": "Message cannot be empty"}

    # Create message
    msg = ChatMessage(
        player_id=player_id,
        player_name=game.players[player_id].name,
        content=content,
        timestamp=time.time()
    )

    # Add to in-memory chat history (max 100 messages)
    game.add_chat_message(msg)

    # Broadcast to all players
    broadcast({
        "type": "chat_message",
        "playerId": player_id,
        "playerName": msg.player_name,
        "content": content,
        "timestamp": msg.timestamp
    })
```

**Success Response**: Server broadcasts `chat_message` to all players

**Error Responses**:
```json
// Empty message
{
  "type": "error",
  "message": "Message cannot be empty",
  "code": "INVALID_MESSAGE"
}

// Chat outside lobby (if enforced)
{
  "type": "error",
  "message": "Chat is only available in the lobby",
  "code": "GAME_NOT_IN_LOBBY"
}
```

---

### `emoji_reaction`

Player sends an emoji reaction.

**Timing**: Only allowed when `game.state == "lobby"`

**Payload**:
```json
{
  "type": "emoji_reaction",
  "emoji": "👍"
}
```

**Field Validation**:
| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `emoji` | `string` | Yes | Must be one of supported emojis (FR-046) |

**Supported Emojis**:
```python
SUPPORTED_EMOJIS = ['👍', '😂', '❤️', '🤔', '🎉', '😎']
```

**Backend Processing**:
```python
def handle_emoji_reaction(player_id: str, emoji: str):
    if emoji not in SUPPORTED_EMOJIS:
        return {"type": "error", "message": f"Unsupported emoji: {emoji}"}

    # No server-side storage (ephemeral, fire-and-forget)
    # Immediately broadcast to all players
    broadcast({
        "type": "emoji_reaction",
        "playerId": player_id,
        "playerName": game.players[player_id].name,
        "emoji": emoji,
        "timestamp": time.time()
    })
```

**Success Response**: Server broadcasts `emoji_reaction` to all players

**Error Responses**:
```json
// Unsupported emoji
{
  "type": "error",
  "message": "Unsupported emoji: 🚀",
  "code": "INVALID_EMOJI"
}
```

---

## Server → Client

### `chat_message`

Broadcast chat message to all players in the lobby.

**Trigger**: After any player sends `chat_message`

**Payload**:
```json
{
  "type": "chat_message",
  "playerId": "player_123",
  "playerName": "Alice",
  "content": "Ready to play!",
  "timestamp": 1704672000.123
}
```

**Fields**:
| Field | Type | Description |
|-------|------|-------------|
| `playerId` | `string` | Sender's player ID |
| `playerName` | `string` | Sender's display name |
| `content` | `string` | Message text (1-200 chars) |
| `timestamp` | `number` | Unix timestamp (seconds since epoch) |

**Frontend Action**:
- Add message to chat feed (Pinia store)
- Display in scrollable chat UI (FR-051)
- Auto-scroll to latest message (FR-052)
- Show player name + message (e.g., "Alice: Ready to play!")

**Success Criteria**: SC-010 - Message appears within 1 second of being sent

---

### `emoji_reaction`

Broadcast emoji reaction to all players in the lobby.

**Trigger**: After any player sends `emoji_reaction`

**Payload**:
```json
{
  "type": "emoji_reaction",
  "playerId": "player_123",
  "playerName": "Alice",
  "emoji": "👍",
  "timestamp": 1704672000.456
}
```

**Fields**:
| Field | Type | Description |
|-------|------|-------------|
| `playerId` | `string` | Sender's player ID |
| `playerName` | `string` | Sender's display name |
| `emoji` | `string` | Emoji character |
| `timestamp` | `number` | Unix timestamp |

**Frontend Action**:
- Display emoji near player's avatar (FR-047)
- Apply fade-out animation over 3 seconds
- Remove from DOM after 3 seconds
- If multiple reactions, stack vertically (FR-048)

**Success Criteria**: SC-009 - Emoji appears within 1 second and fades smoothly

---

## Example Chat Flow

```
1. Alice types "Ready to play!" in chat input
2. Alice clicks "Send" or presses Enter

Client → Server:
{
  "type": "chat_message",
  "content": "Ready to play!"
}

Server validates:
- Is content 1-200 chars? ✓
- Is game in lobby? ✓

Server adds to in-memory chat history (max 100 messages)

Server → All Clients:
{
  "type": "chat_message",
  "playerId": "alice_123",
  "playerName": "Alice",
  "content": "Ready to play!",
  "timestamp": 1704672000.123
}

All clients:
- Add message to chatStore
- Display in chat feed: "Alice: Ready to play!"
- Auto-scroll chat to bottom
```

---

## Example Emoji Flow

```
1. Bob clicks emoji button in lobby
2. Bob selects "👍" from emoji picker

Client → Server:
{
  "type": "emoji_reaction",
  "emoji": "👍"
}

Server validates:
- Is emoji in SUPPORTED_EMOJIS? ✓

Server → All Clients:
{
  "type": "emoji_reaction",
  "playerId": "bob_456",
  "playerName": "Bob",
  "emoji": "👍",
  "timestamp": 1704672000.456
}

All clients:
- Find Bob's avatar in lobby UI
- Display "👍" near Bob's avatar
- Apply CSS fade-out animation (opacity 1 → 0 over 3s)
- Remove element after 3s
```

---

## Frontend Store Integration

```javascript
// chatStore.js (Pinia)
export const useChatStore = defineStore('chat', {
  state: () => ({
    messages: [],  // In-memory only (not persisted)
    recentEmojis: new Map()  // playerId → emoji (for stacking)
  }),

  actions: {
    sendMessage(content) {
      ws.send(JSON.stringify({
        type: 'chat_message',
        content: content.trim()
      }))
    },

    addMessage(msg) {
      this.messages.push(msg)

      // Keep last 100 messages only (Edge Case: prevent unbounded growth)
      if (this.messages.length > 100) {
        this.messages.shift()
      }
    },

    sendEmoji(emoji) {
      ws.send(JSON.stringify({
        type: 'emoji_reaction',
        emoji
      }))
    },

    showEmoji(playerId, emoji) {
      // Add to recent emojis for stacking
      if (!this.recentEmojis.has(playerId)) {
        this.recentEmojis.set(playerId, [])
      }
      this.recentEmojis.get(playerId).push({
        emoji,
        id: Date.now()  // Unique ID for Vue key
      })

      // Remove after 3 seconds
      setTimeout(() => {
        const emojiList = this.recentEmojis.get(playerId)
        emojiList.shift()
        if (emojiList.length === 0) {
          this.recentEmojis.delete(playerId)
        }
      }, 3000)
    }
  }
})

// WebSocket message handlers
if (data.type === 'chat_message') {
  const chatStore = useChatStore()
  chatStore.addMessage({
    playerId: data.playerId,
    playerName: data.playerName,
    content: data.content,
    timestamp: data.timestamp
  })
}

if (data.type === 'emoji_reaction') {
  const chatStore = useChatStore()
  chatStore.showEmoji(data.playerId, data.emoji)
}
```

---

## Frontend Chat Component

```vue
<!-- ChatBox.vue -->
<template>
  <div class="chat-box">
    <!-- Scrollable message feed -->
    <div ref="messageContainer" class="messages" @scroll="handleScroll">
      <div v-for="msg in messages" :key="msg.timestamp" class="message">
        <strong>{{ msg.playerName }}:</strong> {{ msg.content }}
      </div>
    </div>

    <!-- Input and send button -->
    <div class="input-area">
      <input
        v-model="inputText"
        @keyup.enter="sendMessage"
        placeholder="Type a message..."
        maxlength="200"
        class="chat-input"
      />
      <button @click="sendMessage" class="send-btn">Send</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import { useChatStore } from '@/stores/chatStore'

const chatStore = useChatStore()
const inputText = ref('')
const messageContainer = ref(null)
const isAtBottom = ref(true)

const messages = computed(() => chatStore.messages)

function sendMessage() {
  if (inputText.value.trim().length > 0) {
    chatStore.sendMessage(inputText.value)
    inputText.value = ''
  }
}

function handleScroll() {
  const container = messageContainer.value
  isAtBottom.value = container.scrollHeight - container.scrollTop === container.clientHeight
}

// Auto-scroll to bottom when new message arrives (FR-052)
watch(messages, async () => {
  if (isAtBottom.value) {
    await nextTick()
    messageContainer.value.scrollTop = messageContainer.value.scrollHeight
  }
})
</script>

<style scoped>
.messages {
  height: 200px;
  overflow-y: auto;
  border: 1px solid #ccc;
  padding: 8px;
}

.chat-input {
  min-height: 44px; /* Touch-friendly (Constitution III) */
}
</style>
```

---

## Frontend Emoji Component

```vue
<!-- EmojiReactions.vue -->
<template>
  <div class="emoji-overlay">
    <TransitionGroup name="emoji-fade">
      <div
        v-for="emoji in playerEmojis"
        :key="emoji.id"
        class="emoji"
        :style="{ top: `${emoji.index * 30}px` }"
      >
        {{ emoji.emoji }}
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useChatStore } from '@/stores/chatStore'

const props = defineProps({
  playerId: String
})

const chatStore = useChatStore()

const playerEmojis = computed(() => {
  const emojis = chatStore.recentEmojis.get(props.playerId) || []
  return emojis.map((emoji, index) => ({ ...emoji, index }))
})
</script>

<style scoped>
.emoji {
  position: absolute;
  font-size: 24px;
  transition: opacity 3s ease-out;
}

.emoji-fade-enter-active {
  animation: emoji-pop 0.3s ease-out;
}

.emoji-fade-leave-active {
  opacity: 0;
}

@keyframes emoji-pop {
  0% { transform: scale(0); opacity: 0; }
  50% { transform: scale(1.2); }
  100% { transform: scale(1); opacity: 1; }
}
</style>
```

---

## Edge Cases

**Rapid chat spam**:
- ✓ No rate limiting (per spec Edge Case)
- Messages limited to 200 chars (FR-053)
- Frontend keeps last 100 messages in memory (prevent unbounded growth)

**Multiple simultaneous emoji reactions** (4+ players):
- ✓ Emojis stack vertically near avatar (FR-048)
- Each emoji has unique ID (timestamp + playerId)
- Transition animations apply to each independently

**Chat message during game (not lobby)**:
- ✗ Optional enforcement - spec says chat is lobby-only
- Can return error or silently ignore (implementation choice)

**Emoji reaction with unsupported emoji**:
- ✗ Server rejects with `INVALID_EMOJI` error
- Frontend should only allow selection from supported emoji picker

**Player disconnects with active emoji**:
- ✓ Emoji continues fade-out on other clients
- No cleanup needed (ephemeral, 3s timeout)

**Chat history when player reconnects**:
- ✗ Chat is in-memory only, not persisted
- Reconnected player does NOT see previous chat messages
- Edge Case from spec: "Chat messages not persisted, history lost when lobby ends"
