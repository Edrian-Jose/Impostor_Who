<template>
  <div class="max-w-md mx-auto">
    <!-- Game Info Card -->
    <v-card class="pa-6 mb-4 text-center">
      <h2 class="text-2xl font-bold mb-4">Game Lobby</h2>

      <div class="bg-gray-100 rounded-lg p-4 mb-4">
        <p class="text-sm text-gray-600 mb-1">Game Code</p>
        <p class="text-4xl font-bold tracking-widest text-primary">
          {{ gameStore.gameCode }}
        </p>
      </div>

      <div class="bg-blue-50 rounded-lg p-3 mb-4">
        <p class="text-sm text-gray-600 mb-1">Share this link with friends:</p>
        <p class="text-sm font-mono break-all text-primary">
          {{ joinUrl }}
        </p>
        <v-btn
          size="small"
          variant="outlined"
          class="mt-2"
          @click="copyLink"
        >
          <v-icon left size="small">mdi-content-copy</v-icon>
          Copy Link
        </v-btn>
      </div>

      <v-snackbar v-model="showCopied" :timeout="2000" color="success">
        Link copied to clipboard!
      </v-snackbar>
    </v-card>

    <!-- Player List -->
    <PlayerList
      :players="gameStore.players"
      :current-player-name="gameStore.playerName"
      class="mb-4"
    />

    <!-- T033: Display current settings to all players -->
    <v-card class="pa-4 mb-4">
      <h3 class="text-lg font-semibold mb-2">Game Settings</h3>
      <div class="settings-display">
        <div class="setting-row">
          <span class="setting-label">Category:</span>
          <span class="setting-value">{{ settingsStore.category }}</span>
        </div>
        <div class="setting-row">
          <span class="setting-label">Clue Rounds:</span>
          <span class="setting-value">{{ settingsStore.clueRounds }}</span>
        </div>
        <div class="setting-row">
          <span class="setting-label">Clue Timer:</span>
          <span class="setting-value">{{ settingsStore.clueTimer }}</span>
        </div>
        <div class="setting-row">
          <span class="setting-label">Vote Timer:</span>
          <span class="setting-value">{{ settingsStore.voteTimer }}</span>
        </div>
        <div class="setting-row">
          <span class="setting-label">Scoring:</span>
          <span class="setting-value">{{ settingsStore.scoringEnabled ? 'Enabled' : 'Disabled' }}</span>
        </div>
      </div>

      <!-- T032: Game Settings button (host only) -->
      <v-btn
        v-if="gameStore.isHost"
        variant="outlined"
        color="primary"
        size="small"
        class="mt-3"
        block
        @click="showSettings = true"
      >
        <v-icon left size="small">mdi-cog</v-icon>
        Edit Settings
      </v-btn>
    </v-card>

    <!-- Start Game Button (Host Only) -->
    <v-btn
      v-if="gameStore.isHost"
      color="success"
      size="large"
      block
      :disabled="gameStore.players.length < 3"
      @click="startGame"
    >
      <v-icon left>mdi-play</v-icon>
      Start Game
    </v-btn>

    <v-alert
      v-else
      type="info"
      variant="tonal"
      class="mt-4"
    >
      Waiting for host to start the game...
    </v-alert>

    <!-- Leave Button -->
    <v-btn
      variant="text"
      color="error"
      class="mt-4"
      block
      @click="leaveGame"
    >
      Leave Game
    </v-btn>

    <!-- T031: Settings Panel Modal -->
    <v-dialog v-model="showSettings" max-width="600px">
      <SettingsPanel
        :is-host="gameStore.isHost"
        @close="showSettings = false"
        @saved="onSettingsSaved"
      />
    </v-dialog>

    <!-- T034: Toast notification for settings updates -->
    <v-snackbar v-model="showSettingsUpdated" :timeout="3000" color="info">
      {{ settingsUpdateMessage }}
    </v-snackbar>
  </div>
</template>

<script setup>
import { computed, ref, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '../stores/game'
import { useGameSettingsStore } from '../stores/gameSettingsStore'
import { useWebSocket } from '../composables/useWebSocket'
import PlayerList from '../components/PlayerList.vue'
import SettingsPanel from '../components/SettingsPanel.vue'

const router = useRouter()
const gameStore = useGameStore()
const settingsStore = useGameSettingsStore()
const { startGame: wsStartGame, disconnect, onMessage } = useWebSocket()

const showCopied = ref(false)
const showSettings = ref(false)  // T031: Modal visibility
const showSettingsUpdated = ref(false)  // T034: Toast visibility
const settingsUpdateMessage = ref('')  // T034: Toast message

const joinUrl = computed(() => {
  const host = window.location.host
  return `http://${host}/join/${gameStore.gameCode}`
})

// Watch for phase changes to navigate to game
watch(() => gameStore.phase, (newPhase) => {
  if (newPhase === 'playing' || newPhase === 'clues') {
    router.push(`/game/${gameStore.gameCode}`)
  }
})

// Redirect if not connected
watch(() => gameStore.isConnected, (connected) => {
  if (!connected) {
    router.push('/')
  }
}, { immediate: true })

function startGame() {
  wsStartGame()
}

async function copyLink() {
  try {
    await navigator.clipboard.writeText(joinUrl.value)
    showCopied.value = true
  } catch (err) {
    console.error('Failed to copy:', err)
  }
}

function leaveGame() {
  disconnect()
  gameStore.reset()
  router.push('/')
}

function onSettingsSaved() {
  // Settings saved successfully
  showSettings.value = false
}

// T034: Handle settings_updated WebSocket event
onMounted(() => {
  onMessage('settings_updated', (data) => {
    // Update local store
    settingsStore.applySettingsUpdate(data.settings)

    // Show toast notification
    settingsUpdateMessage.value = `${data.updatedByName} updated game settings`
    showSettingsUpdated.value = true
  })

  // T035: Handle error when non-host tries to update settings
  onMessage('error', (data) => {
    if (data.code === 'UNAUTHORIZED' || data.code === 'INVALID_SETTINGS' || data.code === 'GAME_NOT_IN_LOBBY') {
      settingsUpdateMessage.value = data.message
      showSettingsUpdated.value = true
    }
  })

  // Initialize settings from game state on connect
  onMessage('connected', (data) => {
    if (data.settings) {
      settingsStore.applySettingsUpdate(data.settings)
    }
  })
})
</script>

<style scoped>
.settings-display {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.setting-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem 0;
  border-bottom: 1px solid #e5e7eb;
}

.setting-row:last-child {
  border-bottom: none;
}

.setting-label {
  font-weight: 500;
  color: #6b7280;
}

.setting-value {
  font-weight: 600;
  color: #111827;
}
</style>
