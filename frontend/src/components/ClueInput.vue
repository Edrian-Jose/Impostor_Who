<template>
  <div>
    <v-text-field
      v-model="clue"
      label="Your clue"
      placeholder="Enter your clue..."
      variant="outlined"
      :disabled="isSubmitting"
      @keyup.enter="submit"
      hint="Don't use the secret word or repeat previous clues"
      persistent-hint
    />

    <v-alert
      v-if="validationError"
      type="error"
      density="compact"
      class="mt-2 mb-2 text-sm"
      closable
      @click:close="validationError = ''"
    >
      {{ validationError }}
    </v-alert>

    <v-btn
      color="primary"
      size="large"
      block
      :disabled="!clue.trim() || isSubmitting"
      :loading="isSubmitting"
      @click="submit"
    >
      <v-icon left>mdi-send</v-icon>
      Submit Clue
    </v-btn>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useGameStore } from '../stores/game'

const emit = defineEmits(['submit', 'error'])
const gameStore = useGameStore()

const clue = ref('')
const isSubmitting = ref(false)
const validationError = ref('')

// Watch for errors from game store
watch(() => gameStore.error, (newError) => {
  if (newError && isSubmitting.value) {
    // This is likely a clue validation error
    validationError.value = newError
    isSubmitting.value = false
    gameStore.clearError()
  }
})

function submit() {
  if (!clue.value.trim()) return

  validationError.value = ''
  isSubmitting.value = true
  emit('submit', clue.value.trim())

  // Only clear clue on success (after a delay to see if error comes back)
  setTimeout(() => {
    if (!validationError.value) {
      clue.value = ''
    }
    isSubmitting.value = false
  }, 800)
}
</script>
