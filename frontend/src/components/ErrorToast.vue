<template>
  <v-snackbar
    v-model="show"
    :timeout="timeout"
    color="error"
    location="top"
  >
    {{ message }}
    <template #actions>
      <v-btn
        variant="text"
        @click="show = false"
      >
        Close
      </v-btn>
    </template>
  </v-snackbar>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  message: {
    type: String,
    default: ''
  },
  timeout: {
    type: Number,
    default: 5000
  }
})

const emit = defineEmits(['close'])

const show = ref(false)

watch(() => props.message, (newMessage) => {
  if (newMessage) {
    show.value = true
  }
})

watch(show, (isVisible) => {
  if (!isVisible) {
    emit('close')
  }
})
</script>
