<template>
  <div>
    <div v-if="hasVoted" class="text-center py-6">
      <v-icon size="48" color="success">mdi-check-circle</v-icon>
      <p class="mt-2 font-medium text-success">Vote submitted!</p>
      <p class="text-sm text-gray-500">Waiting for other players...</p>
    </div>

    <div v-else class="grid grid-cols-2 gap-3">
      <v-btn
        v-for="player in votablePlayersFiltered"
        :key="player.name"
        color="error"
        variant="outlined"
        size="large"
        class="vote-btn"
        @click="$emit('vote', player.name)"
      >
        <v-icon left>mdi-account</v-icon>
        {{ player.name }}
      </v-btn>
    </div>

    <p v-if="!hasVoted" class="text-center text-sm text-gray-500 mt-4">
      Tap a player to vote for them
    </p>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  players: {
    type: Array,
    required: true
  },
  currentPlayerName: {
    type: String,
    required: true
  },
  hasVoted: {
    type: Boolean,
    default: false
  }
})

defineEmits(['vote'])

// Filter out self and disconnected players
const votablePlayersFiltered = computed(() => {
  return props.players.filter(
    p => p.name !== props.currentPlayerName && p.is_connected
  )
})
</script>

<style scoped>
.vote-btn {
  min-height: 56px;
}
</style>
