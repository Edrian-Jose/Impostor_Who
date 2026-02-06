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

        <!-- T061, T062: Clue Timer (shown to all players) -->
        <ClueTimer
          v-if="timer.isActive"
          :remaining="timer.remaining"
          :is-active="timer.isActive"
          class="mb-4"
        />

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

        <!-- T099, T100: Clue History (replaces ClueDisplay) -->
        <ClueHistory
          :clues="gameStore.clues"
          :totalRounds="gameStore.totalRounds || 1"
          class="mb-4"
        />

        <!-- Voting Panel -->
        <VotingPanel
          :players="gameStore.players"
          :current-player-name="gameStore.playerName"
          :has-voted="gameStore.hasVoted"
          :voters="voters"
          @vote="castVote"
        />

        <!-- Vote Timer (if enabled) - Feature: 002-game-enhancements, T077 -->
        <ClueTimer
          v-if="voteTimer.isActive"
          :remaining="voteTimer.remaining"
          :is-active="voteTimer.isActive"
          class="mb-4"
        />

        <!-- T081: Vote Progress Counter with checkmarks -->
        <v-progress-linear
          :model-value="(voteProgress.votedCount / voteProgress.totalCount) * 100"
          color="primary"
          height="8"
          rounded
          class="mt-4"
        />
        <p class="text-center text-sm text-gray-600 mt-2">
          <v-icon size="small" class="mr-1">mdi-check-circle</v-icon>
          {{ voteProgress.votedCount }} / {{ voteProgress.totalCount }} players voted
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

      <!-- T085: Animated Vote Reveal at bottom (Feature: 002-game-enhancements, US3) -->
      <VoteRevealAnimation
        v-if="voteRevealData.voteResults"
        :voteResults="voteRevealData.voteResults"
        :impostorName="voteRevealData.impostorName"
        :eliminatedPlayer="voteRevealData.eliminatedPlayer"
        @animation-complete="onRevealComplete"
        class="mt-4"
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
import { watch, onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '../stores/game'
import { useWebSocket } from '../composables/useWebSocket'
import { useClueTimer } from '../composables/useClueTimer'
import ClueInput from '../components/ClueInput.vue'
import ClueDisplay from '../components/ClueDisplay.vue'
import VotingPanel from '../components/VotingPanel.vue'
import RevealScreen from '../components/RevealScreen.vue'
import ClueTimer from '../components/ClueTimer.vue'
import ClueHistory from '../components/ClueHistory.vue'
import VoteRevealAnimation from '../components/VoteRevealAnimation.vue'

const router = useRouter()
const gameStore = useGameStore()
const { submitClue: wsSubmitClue, castVote: wsCastVote, endVoting: wsEndVoting, playAgain: wsPlayAgain, disconnect, onMessage } = useWebSocket()

// T054-T058: Clue timer composable
const timer = useClueTimer()

// T077: Vote timer composable (Feature: 002-game-enhancements, US3)
const voteTimer = useClueTimer()  // Reuse same timer logic for vote phase

// T081-T084: Vote progress tracking (Feature: 002-game-enhancements, US3)
const voteProgress = ref({
  votedCount: 0,
  totalCount: 0,
  voters: []
})
const voters = ref([])  // List of player names who have voted

// T085-T086: Vote reveal animation data (Feature: 002-game-enhancements, US3)
const voteRevealData = ref({
  voteResults: null,
  impostorName: null,
  eliminatedPlayer: null
})

// Watch for phase changes
watch(() => gameStore.phase, (newPhase) => {
  if (newPhase === 'lobby') {
    router.push(`/lobby/${gameStore.gameCode}`)
  }

  // T070: Stop clue timer when leaving clues phase
  if (newPhase !== 'clues') {
    timer.stopTimer()
  }

  // Stop vote timer when leaving voting phase
  if (newPhase !== 'voting') {
    voteTimer.stopTimer()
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

// T063-T066: WebSocket event handlers for timer
onMounted(() => {
  // T063: Handle timer_start event
  onMessage('timer_start', (data) => {
    console.log('[DEBUG] Timer started:', data)
    timer.startTimer(data.duration)
  })

  // T064: Handle timer_tick event
  onMessage('timer_tick', (data) => {
    timer.syncTimer(data.remaining)
  })

  // T065: Handle timer_expired event
  onMessage('timer_expired', (data) => {
    console.log('[DEBUG] Timer expired for', data.playerName)
    timer.stopTimer()
  })

  // T066: Handle timer_stopped event (player submitted clue early)
  onMessage('timer_stopped', (data) => {
    console.log('[DEBUG] Timer stopped - player submitted clue')
    timer.stopTimer()
  })

  // T084: Handle vote_progress event (Feature: 002-game-enhancements, US3)
  onMessage('vote_progress', (data) => {
    console.log('[DEBUG] Vote progress:', data)
    voteProgress.value = {
      votedCount: data.votedCount,
      totalCount: data.totalCount,
      voters: data.voters || []
    }
    voters.value = data.voters || []
  })

  // T085: Handle vote_reveal event (Feature: 002-game-enhancements, US3)
  onMessage('vote_reveal', (data) => {
    console.log('[DEBUG] Vote reveal:', data)
    voteRevealData.value = {
      voteResults: data.voteResults,
      impostorName: data.impostorName,
      eliminatedPlayer: data.eliminatedPlayer
    }
    // Stop vote timer when reveal starts
    voteTimer.stopTimer()
  })

  // T077: Handle vote timer start (Feature: 002-game-enhancements, US3)
  onMessage('vote_timer_start', (data) => {
    console.log('[DEBUG] Vote timer started:', data.duration)
    voteTimer.startTimer(data.duration)
  })

  // Stop vote timer on game revealed
  onMessage('game_revealed', () => {
    voteTimer.stopTimer()
  })
})

// Cleanup timers on unmount
onUnmounted(() => {
  timer.stopTimer()
  voteTimer.stopTimer()
})

function onRevealComplete() {
  console.log('[DEBUG] Vote reveal animation complete')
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
