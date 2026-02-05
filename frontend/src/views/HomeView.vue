<template>
  <div class="max-w-md mx-auto">
    <!-- Reconnect Dialog -->
    <v-dialog v-model="showReconnect" max-width="400" persistent>
      <v-card class="pa-6">
        <h3 class="text-lg font-bold mb-4">Rejoin Game?</h3>
        <p class="text-gray-600 mb-4">
          You were in game <strong>{{ lastSession?.gameCode }}</strong> as
          <strong>{{ lastSession?.playerName }}</strong>. Want to rejoin?
        </p>
        <div class="flex gap-3">
          <v-btn
            color="primary"
            block
            :loading="isLoading"
            @click="reconnectToGame"
          >
            Rejoin
          </v-btn>
          <v-btn
            variant="outlined"
            block
            @click="dismissReconnect"
          >
            New Game
          </v-btn>
        </div>
      </v-card>
    </v-dialog>

    <v-card class="pa-6">
      <v-tabs v-model="activeTab" grow class="mb-6">
        <v-tab value="create">Create Game</v-tab>
        <v-tab value="join">Join Game</v-tab>
      </v-tabs>

      <v-window v-model="activeTab">
        <!-- Create Game Tab -->
        <v-window-item value="create">
          <v-form @submit.prevent="createGame">
            <v-text-field
              v-model="hostName"
              label="Your Name"
              placeholder="Enter your name"
              :rules="[rules.required, rules.maxLength]"
              counter="20"
              maxlength="20"
              class="mb-4"
            />

            <v-btn
              type="submit"
              color="primary"
              size="large"
              block
              :loading="isLoading"
              :disabled="!hostName.trim()"
            >
              Create Game
            </v-btn>
          </v-form>
        </v-window-item>

        <!-- Join Game Tab -->
        <v-window-item value="join">
          <v-form @submit.prevent="joinGame">
            <v-text-field
              v-model="gameCode"
              label="Game Code"
              placeholder="Enter 4-letter code"
              :rules="[rules.required, rules.gameCode]"
              maxlength="4"
              class="mb-4"
              @input="gameCode = gameCode.toUpperCase()"
            />

            <v-text-field
              v-model="playerName"
              label="Your Name"
              placeholder="Enter your name"
              :rules="[rules.required, rules.maxLength]"
              counter="20"
              maxlength="20"
              class="mb-4"
            />

            <v-alert
              v-if="joinError"
              type="error"
              class="mb-4"
              closable
              @click:close="joinError = ''"
            >
              {{ joinError }}
            </v-alert>

            <v-btn
              type="submit"
              color="primary"
              size="large"
              block
              :loading="isLoading"
              :disabled="!gameCode.trim() || !playerName.trim()"
            >
              Join Game
            </v-btn>
          </v-form>
        </v-window-item>
      </v-window>
    </v-card>

    <!-- How to Play -->
    <v-card class="pa-4 mt-6">
      <h3 class="text-lg font-bold mb-2">How to Play</h3>
      <ol class="text-sm text-gray-600 list-decimal list-inside space-y-1">
        <li>Host creates a game and shares the code</li>
        <li>Players join using the code</li>
        <li>One player secretly becomes the impostor</li>
        <li>Everyone gives clues about the secret word</li>
        <li>Vote for who you think is the impostor!</li>
      </ol>
    </v-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useGameStore } from '../stores/game'
import { useWebSocket } from '../composables/useWebSocket'
import { getDeviceId, storeSession, getLastSession, clearSession } from '../utils/device'

const router = useRouter()
const route = useRoute()
const gameStore = useGameStore()
const { connect } = useWebSocket()

const activeTab = ref('create')
const hostName = ref('')
const gameCode = ref('')
const playerName = ref('')
const isLoading = ref(false)
const joinError = ref('')
const showReconnect = ref(false)
const lastSession = ref(null)

const rules = {
  required: v => !!v?.trim() || 'Required',
  maxLength: v => v.length <= 20 || 'Max 20 characters',
  gameCode: v => /^[A-Z]{4}$/.test(v) || 'Must be 4 letters'
}

// Check for reconnection opportunity
onMounted(() => {
  if (route.params.code) {
    // Direct join link
    gameCode.value = route.params.code.toUpperCase()
    activeTab.value = 'join'
  } else {
    // Check for last session
    const session = getLastSession()
    if (session && !gameStore.isConnected) {
      lastSession.value = session
      showReconnect.value = true
    }
  }
})

async function reconnectToGame() {
  if (!lastSession.value) return

  isLoading.value = true
  const deviceId = getDeviceId()

  try {
    await connect(lastSession.value.gameCode, lastSession.value.playerName, deviceId)

    // Wait a moment for state to be applied
    await new Promise(resolve => setTimeout(resolve, 100))

    // Navigate based on current phase
    const currentPhase = gameStore.phase
    if (currentPhase === 'lobby') {
      router.push(`/lobby/${lastSession.value.gameCode}`)
    } else if (currentPhase === 'playing' || currentPhase === 'clues' || currentPhase === 'voting' || currentPhase === 'reveal') {
      router.push(`/game/${lastSession.value.gameCode}`)
    } else {
      // Default to lobby
      router.push(`/lobby/${lastSession.value.gameCode}`)
    }

    showReconnect.value = false
  } catch (error) {
    console.error('Reconnection failed:', error)
    clearSession()
    showReconnect.value = false
    joinError.value = 'Could not reconnect. Game may have ended.'
  } finally {
    isLoading.value = false
  }
}

function dismissReconnect() {
  clearSession()
  showReconnect.value = false
  lastSession.value = null
}

async function createGame() {
  if (!hostName.value.trim()) return

  isLoading.value = true
  joinError.value = ''

  const deviceId = getDeviceId()

  try {
    const response = await fetch('/api/games', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        host_name: hostName.value.trim(),
        device_id: deviceId
      })
    })

    if (!response.ok) {
      throw new Error('Failed to create game')
    }

    const data = await response.json()

    // Store session for reconnection
    storeSession(data.game_code, hostName.value.trim())

    // Connect to WebSocket
    await connect(data.game_code, hostName.value.trim(), deviceId)

    // Navigate to lobby
    router.push(`/lobby/${data.game_code}`)
  } catch (error) {
    console.error('Error creating game:', error)
    joinError.value = 'Failed to create game. Please try again.'
  } finally {
    isLoading.value = false
  }
}

async function joinGame() {
  if (!gameCode.value.trim() || !playerName.value.trim()) return

  isLoading.value = true
  joinError.value = ''

  const code = gameCode.value.toUpperCase()
  const deviceId = getDeviceId()

  try {
    // First check if game exists
    const checkResponse = await fetch(`/api/games/${code}`)

    if (!checkResponse.ok) {
      joinError.value = 'Game not found'
      return
    }

    const gameInfo = await checkResponse.json()

    if (!gameInfo.can_join) {
      joinError.value = gameInfo.reason || 'Cannot join this game'
      return
    }

    // Store session for reconnection
    storeSession(code, playerName.value.trim())

    // Connect to WebSocket (which also adds player to game)
    await connect(code, playerName.value.trim(), deviceId)

    // Navigate to lobby
    router.push(`/lobby/${code}`)
  } catch (error) {
    console.error('Error joining game:', error)
    joinError.value = error.message || 'Failed to join game'
  } finally {
    isLoading.value = false
  }
}
</script>
