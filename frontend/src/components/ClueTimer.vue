<template>
  <div v-if="isActive" class="clue-timer" :class="{ warning: isWarning }">
    <div class="timer-circle">
      <div class="timer-display">
        {{ remaining }}
      </div>
      <div class="timer-label">seconds</div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  remaining: {
    type: Number,
    required: true
  },
  isActive: {
    type: Boolean,
    default: false
  }
})

// T060: Visual warning state at 5 seconds or less
const isWarning = computed(() => props.remaining <= 5 && props.remaining > 0)
</script>

<style scoped>
.clue-timer {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 1rem;
  margin: 1rem 0;
}

.timer-circle {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  border: 4px solid #3b82f6;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  background: white;
  transition: all 0.3s ease;
}

.timer-display {
  font-size: 3rem;
  font-weight: bold;
  color: #3b82f6;
  line-height: 1;
}

.timer-label {
  font-size: 0.75rem;
  color: #6b7280;
  margin-top: 0.25rem;
}

/* T060: Warning state at 5 seconds */
.warning .timer-circle {
  border-color: #ef4444;
  background: #fee2e2;
  animation: pulse 0.5s ease-in-out infinite alternate;
}

.warning .timer-display {
  color: #ef4444;
}

@keyframes pulse {
  from {
    transform: scale(1);
    box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.4);
  }
  to {
    transform: scale(1.05);
    box-shadow: 0 0 0 8px rgba(239, 68, 68, 0);
  }
}

/* Mobile optimizations */
@media (max-width: 640px) {
  .timer-circle {
    width: 100px;
    height: 100px;
  }

  .timer-display {
    font-size: 2.5rem;
  }
}
</style>
