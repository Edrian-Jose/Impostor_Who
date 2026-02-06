<template>
  <!-- T030: Host-only visibility check -->
  <div v-if="isHost" class="settings-panel">
    <div class="settings-header">
      <h2>Game Settings</h2>
      <button @click="$emit('close')" class="close-btn" aria-label="Close settings">
        ×
      </button>
    </div>

    <form @submit.prevent="saveSettings" class="settings-form">
      <!-- T023: Category dropdown -->
      <div class="form-group">
        <label for="category">Word Category</label>
        <select
          id="category"
          v-model="localSettings.category"
          @change="onCategoryChange"
          class="form-control"
        >
          <option value="Food">Food</option>
          <option value="Animals">Animals</option>
          <option value="Movies">Movies</option>
          <option value="Objects">Objects</option>
          <option value="Sports">Sports</option>
          <option value="Custom">Custom</option>
        </select>
      </div>

      <!-- T024: Conditional custom words text area (shown when category="Custom") -->
      <div v-if="localSettings.category === 'Custom'" class="form-group">
        <label for="customWords">Custom Words (one per line, minimum 10)</label>
        <textarea
          id="customWords"
          v-model="customWordsText"
          class="form-control custom-words-textarea"
          placeholder="Enter custom words, one per line&#10;&#10;Example:&#10;banana&#10;apple&#10;grape&#10;..."
          rows="8"
        ></textarea>
        <small class="form-text">
          {{ customWordCount }} words entered (minimum 10 required)
        </small>
      </div>

      <!-- T025: Clue rounds selector (1, 2, or 3 rounds) -->
      <div class="form-group">
        <label>Number of Clue Rounds</label>
        <div class="button-group">
          <button
            v-for="rounds in [1, 2, 3]"
            :key="rounds"
            type="button"
            :class="['btn-option', { active: localSettings.clueRounds === rounds }]"
            @click="localSettings.clueRounds = rounds"
          >
            {{ rounds }} Round{{ rounds > 1 ? 's' : '' }}
          </button>
        </div>
      </div>

      <!-- T026: Clue timer dropdown (Off, 10s, 15s, 30s) -->
      <div class="form-group">
        <label for="clueTimer">Clue Time Limit</label>
        <select
          id="clueTimer"
          v-model="localSettings.clueTimer"
          class="form-control"
        >
          <option value="Off">Off (No Limit)</option>
          <option value="10s">10 seconds</option>
          <option value="15s">15 seconds</option>
          <option value="30s">30 seconds</option>
        </select>
      </div>

      <!-- T027: Vote timer dropdown (30s, 60s, 90s, Unlimited) -->
      <div class="form-group">
        <label for="voteTimer">Vote Time Limit</label>
        <select
          id="voteTimer"
          v-model="localSettings.voteTimer"
          class="form-control"
        >
          <option value="30s">30 seconds</option>
          <option value="60s">60 seconds</option>
          <option value="90s">90 seconds</option>
          <option value="Unlimited">Unlimited</option>
        </select>
      </div>

      <!-- T028: Scoring enabled checkbox (default: OFF) -->
      <div class="form-group">
        <label class="checkbox-label">
          <input
            type="checkbox"
            v-model="localSettings.scoringEnabled"
            class="checkbox-input"
          />
          <span>Enable Scoring & Leaderboard</span>
        </label>
        <small class="form-text">
          Track points across multiple games in this session
        </small>
      </div>

      <!-- T029: Save Settings button -->
      <div class="form-actions">
        <button type="submit" class="btn-primary">
          Save Settings
        </button>
        <button type="button" @click="$emit('close')" class="btn-secondary">
          Cancel
        </button>
      </div>

      <!-- T036: Display validation error message -->
      <div v-if="errorMessage" class="error-message">
        {{ errorMessage }}
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { useGameSettingsStore } from '../stores/gameSettingsStore'
import { useWebSocket } from '../composables/useWebSocket'

const props = defineProps({
  isHost: {
    type: Boolean,
    required: true
  }
})

const emit = defineEmits(['close', 'saved'])

const settingsStore = useGameSettingsStore()
const { category, customWords, clueRounds, clueTimer, voteTimer, scoringEnabled } = storeToRefs(settingsStore)
const { send } = useWebSocket()

// Local state for form inputs
const localSettings = ref({
  category: category.value,
  clueRounds: clueRounds.value,
  clueTimer: clueTimer.value,
  voteTimer: voteTimer.value,
  scoringEnabled: scoringEnabled.value
})

// Custom words as text (one per line)
const customWordsText = ref(
  customWords.value ? customWords.value.join('\n') : ''
)

// Error message for validation (T036)
const errorMessage = ref('')

// Computed: Count custom words
const customWordCount = computed(() => {
  if (!customWordsText.value) return 0
  const words = customWordsText.value
    .split('\n')
    .map(w => w.trim())
    .filter(w => w.length > 0)
  return words.length
})

// T039: Clear custom words when changing category from Custom
const onCategoryChange = (event) => {
  const newCategory = event.target.value
  settingsStore.setCategory(newCategory)

  if (newCategory !== 'Custom') {
    customWordsText.value = ''
  }
}

// Save settings
const saveSettings = () => {
  errorMessage.value = ''

  // T036: Validate custom word list has 10+ words if category is Custom
  if (localSettings.value.category === 'Custom') {
    const words = customWordsText.value
      .split('\n')
      .map(w => w.trim())
      .filter(w => w.length > 0)

    if (words.length < 10) {
      errorMessage.value = `Custom word list must contain at least 10 words. You have ${words.length}.`
      return
    }

    // Update store with parsed custom words
    settingsStore.customWords = words
  }

  // Update store with local settings
  settingsStore.category = localSettings.value.category
  settingsStore.clueRounds = localSettings.value.clueRounds
  settingsStore.clueTimer = localSettings.value.clueTimer
  settingsStore.voteTimer = localSettings.value.voteTimer
  settingsStore.scoringEnabled = localSettings.value.scoringEnabled

  console.log('[DEBUG] Saving settings:', {
    category: settingsStore.category,
    clueRounds: settingsStore.clueRounds,
    clueTimer: settingsStore.clueTimer,
    voteTimer: settingsStore.voteTimer,
    scoringEnabled: settingsStore.scoringEnabled
  })

  // T020: Send to backend via WebSocket
  const payload = { settings: settingsStore.settingsPayload }
  console.log('[DEBUG] Sending to backend:', payload)
  send('update_settings', payload)

  // Close panel
  emit('saved')
  emit('close')
}
</script>

<style scoped>
.settings-panel {
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  max-width: 500px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
}

.settings-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 1.5rem;
  border-bottom: 1px solid #e5e7eb;
}

.settings-header h2 {
  margin: 0;
  font-size: 1.5rem;
  color: #111827;
}

.close-btn {
  background: none;
  border: none;
  font-size: 2rem;
  color: #6b7280;
  cursor: pointer;
  padding: 0;
  width: 2rem;
  height: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 44px; /* Touch-friendly */
  min-width: 44px;
}

.close-btn:hover {
  color: #111827;
}

.settings-form {
  padding: 1.5rem;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: #374151;
}

.form-control {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #d1d5db;
  border-radius: 4px;
  font-size: 1rem;
  min-height: 44px; /* Touch-friendly */
}

.form-control:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.custom-words-textarea {
  font-family: monospace;
  resize: vertical;
}

.button-group {
  display: flex;
  gap: 0.5rem;
}

.btn-option {
  flex: 1;
  padding: 0.75rem 1rem;
  border: 2px solid #d1d5db;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
  min-height: 44px; /* Touch-friendly */
}

.btn-option:hover {
  border-color: #3b82f6;
}

.btn-option.active {
  border-color: #3b82f6;
  background: #eff6ff;
  color: #3b82f6;
  font-weight: 600;
}

.checkbox-label {
  display: flex;
  align-items: center;
  cursor: pointer;
}

.checkbox-input {
  margin-right: 0.75rem;
  width: 1.25rem;
  height: 1.25rem;
  cursor: pointer;
}

.form-text {
  display: block;
  margin-top: 0.25rem;
  font-size: 0.875rem;
  color: #6b7280;
}

.form-actions {
  display: flex;
  gap: 1rem;
  margin-top: 2rem;
}

.btn-primary, .btn-secondary {
  flex: 1;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  min-height: 44px; /* Touch-friendly */
}

.btn-primary {
  background: #3b82f6;
  color: white;
}

.btn-primary:hover {
  background: #2563eb;
}

.btn-secondary {
  background: #e5e7eb;
  color: #374151;
}

.btn-secondary:hover {
  background: #d1d5db;
}

.error-message {
  margin-top: 1rem;
  padding: 0.75rem;
  background: #fee2e2;
  border: 1px solid #fecaca;
  border-radius: 4px;
  color: #dc2626;
  font-size: 0.875rem;
}

/* Mobile responsive */
@media (max-width: 640px) {
  .settings-panel {
    max-width: 100%;
    border-radius: 0;
    max-height: 100vh;
  }

  .button-group {
    flex-direction: column;
  }

  .form-actions {
    flex-direction: column;
  }
}
</style>
