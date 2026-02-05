<template>
  <div class="text-center">
    <!-- Winner Banner -->
    <v-card
      :color="result.winner === 'players' ? 'success' : 'error'"
      class="pa-6 mb-4"
      dark
    >
      <v-icon size="64" class="mb-2">
        {{ result.winner === 'players' ? 'mdi-trophy' : 'mdi-incognito' }}
      </v-icon>
      <h2 class="text-3xl font-bold mb-2">
        {{ result.winner === 'players' ? 'Players Win!' : 'Impostor Wins!' }}
      </h2>
      <p class="text-lg opacity-90">
        {{ result.winner === 'players' ? 'The impostor was caught!' : 'The impostor escaped!' }}
      </p>
    </v-card>

    <!-- Impostor Reveal -->
    <v-card class="pa-4 mb-4">
      <h3 class="font-bold mb-2">The Impostor Was:</h3>
      <p class="text-2xl font-bold text-red-600">
        {{ result.impostorName }}
        <span v-if="result.impostorName === playerName" class="text-sm">(You!)</span>
      </p>
    </v-card>

    <!-- Secret Word -->
    <v-card class="pa-4 mb-4">
      <h3 class="font-bold mb-2">The Secret Word Was:</h3>
      <p class="text-2xl font-bold text-primary uppercase">
        {{ result.secretWord }}
      </p>
    </v-card>

    <!-- Vote Results -->
    <v-card class="pa-4 mb-4">
      <h3 class="font-bold mb-3">Vote Results</h3>
      <div class="space-y-2">
        <div
          v-for="(count, name) in sortedVotes"
          :key="name"
          class="flex justify-between items-center p-2 rounded"
          :class="{
            'bg-red-100': name === result.impostorName,
            'bg-gray-100': name !== result.impostorName
          }"
        >
          <span class="font-medium">
            {{ name }}
            <v-chip
              v-if="name === result.impostorName"
              color="error"
              size="x-small"
              label
              class="ml-2"
            >
              IMPOSTOR
            </v-chip>
          </span>
          <span class="font-bold text-lg">
            {{ count }} vote{{ count !== 1 ? 's' : '' }}
          </span>
        </div>
      </div>
    </v-card>

    <!-- Action Buttons -->
    <div class="space-y-3">
      <v-btn
        v-if="isHost"
        color="primary"
        size="large"
        block
        @click="$emit('play-again')"
      >
        <v-icon left>mdi-refresh</v-icon>
        Play Again
      </v-btn>

      <v-btn
        v-else
        variant="outlined"
        size="large"
        block
        disabled
      >
        Waiting for host to restart...
      </v-btn>

      <v-btn
        variant="text"
        color="error"
        block
        @click="$emit('leave')"
      >
        Leave Game
      </v-btn>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  result: {
    type: Object,
    required: true
  },
  isHost: {
    type: Boolean,
    default: false
  },
  playerName: {
    type: String,
    default: ''
  }
})

defineEmits(['play-again', 'leave'])

// Sort votes by count descending
const sortedVotes = computed(() => {
  if (!props.result.voteResults) return {}

  return Object.entries(props.result.voteResults)
    .sort(([, a], [, b]) => b - a)
    .reduce((obj, [key, val]) => {
      obj[key] = val
      return obj
    }, {})
})
</script>

<style scoped>
.space-y-2 > * + * {
  margin-top: 0.5rem;
}
.space-y-3 > * + * {
  margin-top: 0.75rem;
}
</style>
