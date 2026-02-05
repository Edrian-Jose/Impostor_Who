<template>
  <div class="max-w-md mx-auto">
    <!-- Word Reveal / Playing Phase -->
    <template v-if="gameStore.phase === 'playing'">
      <v-card class="pa-6 text-center">
        <template v-if="gameStore.isImpostor">
          <div class="impostor-reveal">
            <v-icon size="80" color="error" class="mb-4">mdi-incognito</v-icon>
            <h2 class="text-3xl font-bold text-red-600 mb-2">
              You are the IMPOSTOR!
            </h2>
            <p class="text-gray-600">
              Try to blend in without knowing the word.
            </p>
          </div>
        </template>
        <template v-else>
          <v-icon size="80" color="success" class="mb-4">mdi-eye</v-icon>
          <h2 class="text-xl font-bold mb-2">Your secret word is:</h2>
          <p class="text-4xl font-bold text-primary uppercase tracking-wider">
            {{ gameStore.secretWord }}
          </p>
        </template>

        <p class="text-sm text-gray-500 mt-6">
          Get ready to give clues...
        </p>
      </v-card>
    </template>

    <!-- Clue Phase -->
    <template v-else-if="gameStore.phase === 'clues'">
      <v-card class="pa-6 mb-4">
        <h2 class="text-xl font-bold mb-4 text-center">Clue Round</h2>

        <!-- Turn Indicator -->
        <v-alert
          :type="gameStore.isMyTurn ? 'success' : 'info'"
          variant="tonal"
          class="mb-4"
        >
          <template v-if="gameStore.isMyTurn">
            <strong>Your turn!</strong> Give a clue about the word.
          </template>
          <template v-else>
            Waiting for <strong>{{ gameStore.currentPlayer }}</strong> to give a clue...
          </template>
        </v-alert>

        <!-- Clue Input (when it's your turn) -->
        <ClueInput
          v-if="gameStore.isMyTurn"
          @submit="submitClue"
          class="mb-4"
        />

        <!-- Helper Clue for First-Turn Impostor -->
        <v-alert
          v-if="gameStore.isImpostor && gameStore.isMyTurn && gameStore.helperClue"
          type="warning"
          variant="tonal"
          class="mb-4"
        >
          <div class="text-center">
            <p class="text-sm font-bold mb-1">Helper Clue (for your turn only):</p>
            <p class="text-2xl font-bold text-orange-600">{{ gameStore.helperClue }}</p>
            <p class="text-xs text-gray-600 mt-2">
              Use this to help you give a believable clue!
            </p>
          </div>
        </v-alert>

        <!-- Your word reminder (if not impostor) -->
        <div v-if="!gameStore.isImpostor" class="text-center mb-4 p-3 bg-blue-50 rounded-lg">
          <p class="text-sm text-gray-600">Your word:</p>
          <p class="font-bold text-primary text-lg">{{ gameStore.secretWord }}</p>
        </div>
        <div v-else class="text-center mb-4 p-3 bg-red-50 rounded-lg">
          <p class="text-sm text-gray-600">You are the</p>
          <p class="font-bold text-red-600 text-lg">IMPOSTOR</p>
          <p v-if="gameStore.helperClue && !gameStore.isMyTurn" class="text-xs text-gray-500 mt-1">
            (Helper clue was shown on your turn)
          </p>
        </div>

        <!-- Clues Display -->
        <ClueDisplay :clues="gameStore.clues" />
      </v-card>

      <!-- Turn Order -->
      <v-card variant="outlined" class="pa-4">
        <h3 class="font-bold mb-2">Turn Order</h3>
        <div class="flex flex-wrap gap-2">
          <v-chip
            v-for="(name, index) in gameStore.turnOrder"
            :key="name"
            :color="getTurnChipColor(index)"
            :variant="index === gameStore.currentTurnIndex ? 'elevated' : 'outlined'"
            size="small"
          >
            {{ index + 1 }}. {{ name }}
            <v-icon v-if="index < gameStore.currentTurnIndex" end size="small">mdi-check</v-icon>
          </v-chip>
        </div>
      </v-card>
    </template>

    <!-- Voting Phase -->
    <template v-else-if="gameStore.phase === 'voting'">
      <v-card class="pa-6 mb-4">
        <h2 class="text-xl font-bold mb-4 text-center">Vote for the Impostor!</h2>

        <!-- Clues Review -->
        <ClueDisplay :clues="gameStore.clues" class="mb-4" />

        <!-- Voting Panel -->
        <VotingPanel
          :players="gameStore.players"
          :current-player-name="gameStore.playerName"
          :has-voted="gameStore.hasVoted"
          @vote="castVote"
        />

        <!-- Vote Progress -->
        <v-progress-linear
          :model-value="(gameStore.votesCast / gameStore.votesNeeded) * 100"
          color="primary"
          height="8"
          rounded
          class="mt-4"
        />
        <p class="text-center text-sm text-gray-600 mt-2">
          {{ gameStore.votesCast }} / {{ gameStore.votesNeeded }} votes
        </p>

        <!-- End Voting Button (Host only) -->
        <v-btn
          v-if="gameStore.isHost && gameStore.votesCast > 0"
          color="warning"
          variant="outlined"
          block
          class="mt-4"
          @click="endVoting"
        >
          End Voting Early
        </v-btn>
      </v-card>
    </template>

    <!-- Reveal Phase -->
    <template v-else-if="gameStore.phase === 'reveal'">
      <RevealScreen
        :result="gameStore.result"
        :is-host="gameStore.isHost"
        :player-name="gameStore.playerName"
        @play-again="playAgain"
        @leave="leaveGame"
      />
    </template>

    <!-- Fallback -->
    <template v-else>
      <v-card class="pa-6 text-center">
        <v-progress-circular indeterminate color="primary" />
        <p class="mt-4">Loading game...</p>
      </v-card>
    </template>
  </div>
</template>

<script setup>
import { watch } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '../stores/game'
import { useWebSocket } from '../composables/useWebSocket'
import ClueInput from '../components/ClueInput.vue'
import ClueDisplay from '../components/ClueDisplay.vue'
import VotingPanel from '../components/VotingPanel.vue'
import RevealScreen from '../components/RevealScreen.vue'

const router = useRouter()
const gameStore = useGameStore()
const { submitClue: wsSubmitClue, castVote: wsCastVote, endVoting: wsEndVoting, playAgain: wsPlayAgain, disconnect } = useWebSocket()

// Watch for phase changes
watch(() => gameStore.phase, (newPhase) => {
  if (newPhase === 'lobby') {
    router.push(`/lobby/${gameStore.gameCode}`)
  }
})

// Redirect if not connected
watch(() => gameStore.isConnected, (connected) => {
  if (!connected) {
    router.push('/')
  }
}, { immediate: true })

function getTurnChipColor(index) {
  if (index < gameStore.currentTurnIndex) return 'success'
  if (index === gameStore.currentTurnIndex) return 'primary'
  return 'default'
}

function submitClue(clue) {
  wsSubmitClue(clue)
}

function castVote(targetName) {
  wsCastVote(targetName)
}

function endVoting() {
  wsEndVoting()
}

function playAgain() {
  wsPlayAgain()
}

function leaveGame() {
  disconnect()
  gameStore.reset()
  router.push('/')
}
</script>

<style scoped>
.impostor-reveal {
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.02); }
}
</style>
