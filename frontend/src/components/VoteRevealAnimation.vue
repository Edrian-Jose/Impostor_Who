<template>
  <v-card variant="outlined" class="vote-reveal-card">
    <div class="vote-reveal-header">
      <h3 class="font-bold text-lg">Vote Results</h3>
      <p class="text-sm text-gray-600">
        {{ eliminatedPlayer ? `${eliminatedPlayer} was eliminated!` : 'No one was eliminated' }}
      </p>
    </div>

    <div class="vote-reveal-content">
      <TransitionGroup name="reveal" tag="div" class="vote-results">
        <div
          v-for="(result, index) in revealedVotes"
          :key="result.playerName"
          :style="{ transitionDelay: `${index * 0.3}s` }"
          :class="['vote-bar-container', {
            'is-impostor': result.playerName === impostorName,
            'is-eliminated': result.playerName === eliminatedPlayer
          }]"
        >
          <div class="vote-bar-header">
            <div class="player-info">
              <v-avatar size="32" color="primary">
                <span class="text-white text-sm font-bold">
                  {{ getInitials(result.playerName) }}
                </span>
              </v-avatar>
              <span class="player-name">{{ result.playerName }}</span>
              <v-chip
                v-if="result.playerName === impostorName"
                color="error"
                size="x-small"
                label
                class="ml-2"
              >
                IMPOSTOR
              </v-chip>
            </div>
            <span class="vote-count">
              {{ result.votes }} vote{{ result.votes !== 1 ? 's' : '' }}
            </span>
          </div>

          <div class="vote-bar-track">
            <div
              class="vote-bar-fill"
              :style="{
                width: `${result.percentage}%`,
                backgroundColor: getBarColor(result.playerName)
              }"
            ></div>
          </div>
        </div>
      </TransitionGroup>

      <div v-if="!animationComplete" class="reveal-progress">
        <v-progress-linear indeterminate color="primary" height="2"></v-progress-linear>
      </div>
    </div>
  </v-card>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'

const props = defineProps({
  voteResults: {
    type: Object,
    required: true,
    default: () => ({})
  },
  impostorName: {
    type: String,
    required: true
  },
  eliminatedPlayer: {
    type: String,
    default: null
  }
})

const emit = defineEmits(['animation-complete'])

const revealedVotes = ref([])
const animationComplete = ref(false)

// Calculate total votes
const totalVotes = computed(() => {
  return Object.values(props.voteResults).reduce((sum, count) => sum + count, 0)
})

// Prepare vote data sorted by vote count (descending)
const sortedVoteData = computed(() => {
  return Object.entries(props.voteResults)
    .map(([playerName, votes]) => ({
      playerName,
      votes,
      percentage: totalVotes.value > 0 ? (votes / totalVotes.value) * 100 : 0
    }))
    .sort((a, b) => b.votes - a.votes)
})

// Get player initials
const getInitials = (name) => {
  return name.slice(0, 2).toUpperCase()
}

// Get bar color based on player role
const getBarColor = (playerName) => {
  if (playerName === props.impostorName) {
    return '#ef4444' // Red for impostor
  }
  return '#3b82f6' // Blue for non-impostors
}

// Staggered reveal animation
const revealVotes = () => {
  revealedVotes.value = []
  animationComplete.value = false

  sortedVoteData.value.forEach((voteData, index) => {
    setTimeout(() => {
      revealedVotes.value.push(voteData)

      // Mark animation complete after last item
      if (index === sortedVoteData.value.length - 1) {
        setTimeout(() => {
          animationComplete.value = true
          emit('animation-complete')
        }, 800) // Wait for bar fill animation to complete
      }
    }, index * 300) // 0.3s stagger per player
  })
}

// Start animation on mount
onMounted(() => {
  revealVotes()
})

// Restart animation if vote results change
watch(() => props.voteResults, () => {
  revealVotes()
}, { deep: true })
</script>

<style scoped>
.vote-reveal-card {
  width: 100%;
  max-width: 600px;
  margin: 0 auto;
}

.vote-reveal-header {
  padding: 1rem 1.25rem;
  border-bottom: 1px solid #e5e7eb;
  background-color: #f9fafb;
}

.vote-reveal-content {
  padding: 1rem;
}

.vote-results {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.vote-bar-container {
  padding: 0.75rem;
  border-radius: 8px;
  background-color: #f9fafb;
  border: 2px solid transparent;
  transition: all 0.3s ease;
}

.vote-bar-container.is-impostor {
  border-color: #ef4444;
  background-color: #fef2f2;
}

.vote-bar-container.is-eliminated {
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.2);
}

.vote-bar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.player-info {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.player-name {
  font-weight: 600;
  color: #111827;
}

.vote-count {
  font-weight: 700;
  font-size: 1.125rem;
  color: #374151;
}

.vote-bar-track {
  width: 100%;
  height: 24px;
  background-color: #e5e7eb;
  border-radius: 12px;
  overflow: hidden;
  position: relative;
}

.vote-bar-fill {
  height: 100%;
  border-radius: 12px;
  transition: width 0.8s ease-out;
  position: relative;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.1);
}

.reveal-progress {
  margin-top: 1rem;
}

/* Vue TransitionGroup animations */
.reveal-enter-active {
  transition: all 0.5s ease;
}

.reveal-enter-from {
  opacity: 0;
  transform: translateX(-30px);
}

.reveal-move {
  transition: transform 0.5s ease;
}

/* Mobile optimization */
@media (max-width: 640px) {
  .vote-reveal-content {
    padding: 0.75rem;
  }

  .vote-bar-container {
    padding: 0.5rem;
  }

  .player-name {
    font-size: 0.875rem;
  }

  .vote-count {
    font-size: 1rem;
  }

  .vote-bar-track {
    height: 20px;
  }
}

/* Touch-friendly tap targets */
.vote-bar-container {
  min-height: 44px;
}
</style>
