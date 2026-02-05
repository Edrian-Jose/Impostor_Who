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
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '../stores/game'
import { useWebSocket } from '../composables/useWebSocket'
import PlayerList from '../components/PlayerList.vue'

const router = useRouter()
const gameStore = useGameStore()
const { startGame: wsStartGame, disconnect } = useWebSocket()

const showCopied = ref(false)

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
</script>
