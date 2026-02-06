<template>
  <v-card variant="outlined" class="clue-history-card">
    <div class="clue-history-header">
      <h3 class="font-bold text-lg">Clue History</h3>
      <p class="text-sm text-gray-600">Review all clues before voting</p>
    </div>

    <div v-if="clues.length === 0" class="text-gray-500 text-center py-8">
      No clues yet...
    </div>

    <div v-else class="clue-history-content">
      <div v-for="round in roundsWithClues" :key="round" class="round-section">
        <div class="round-header">
          <v-chip color="primary" size="small" label>
            Round {{ round }}
          </v-chip>
        </div>

        <v-list density="compact" class="bg-transparent">
          <v-list-item
            v-for="(clue, index) in getCluesForRound(round)"
            :key="`${round}-${index}`"
            class="clue-item"
          >
            <template #prepend>
              <v-avatar size="32" color="primary" class="mr-3">
                <span class="text-white text-sm font-bold">
                  {{ getInitials(clue.player_name) }}
                </span>
              </v-avatar>
            </template>

            <v-list-item-title class="font-medium text-sm">
              {{ clue.player_name }}
            </v-list-item-title>

            <v-list-item-subtitle class="text-base font-semibold text-gray-800 mt-1">
              "{{ clue.text }}"
            </v-list-item-subtitle>
          </v-list-item>
        </v-list>
      </div>
    </div>
  </v-card>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  clues: {
    type: Array,
    required: true,
    default: () => []
  },
  totalRounds: {
    type: Number,
    default: 1
  }
})

// Get unique rounds that have clues (sorted chronologically)
const roundsWithClues = computed(() => {
  const rounds = [...new Set(props.clues.map(c => c.round_number || 1))]
  return rounds.sort((a, b) => a - b)
})

// Filter clues for a specific round
const getCluesForRound = (round) => {
  return props.clues.filter(c => (c.round_number || 1) === round)
}

// Get player initials (first 2 characters)
const getInitials = (name) => {
  return name.slice(0, 2).toUpperCase()
}
</script>

<style scoped>
.clue-history-card {
  max-height: 70vh;
  display: flex;
  flex-direction: column;
}

.clue-history-header {
  padding: 1rem 1.25rem;
  border-bottom: 1px solid #e5e7eb;
  background-color: #f9fafb;
}

.clue-history-content {
  overflow-y: auto;
  flex: 1;
  padding: 0.5rem 0;
}

.round-section {
  margin-bottom: 1rem;
}

.round-header {
  padding: 0.75rem 1.25rem;
  display: flex;
  align-items: center;
}

.clue-item {
  padding: 0.5rem 1.25rem;
  border-left: 3px solid transparent;
  transition: all 0.2s ease;
}

.clue-item:hover {
  background-color: rgba(59, 130, 246, 0.05);
  border-left-color: #3b82f6;
}

/* Mobile optimization */
@media (max-width: 640px) {
  .clue-history-card {
    max-height: 60vh;
  }

  .clue-history-header h3 {
    font-size: 1rem;
  }

  .clue-history-header p {
    font-size: 0.75rem;
  }
}

/* Smooth scrolling */
.clue-history-content {
  scroll-behavior: smooth;
  -webkit-overflow-scrolling: touch;
}

/* Custom scrollbar for webkit browsers */
.clue-history-content::-webkit-scrollbar {
  width: 8px;
}

.clue-history-content::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.clue-history-content::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 4px;
}

.clue-history-content::-webkit-scrollbar-thumb:hover {
  background: #555;
}
</style>
