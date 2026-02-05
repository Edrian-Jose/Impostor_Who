<template>
  <v-app>
    <v-main class="bg-gray-100 min-h-screen">
      <v-container fluid class="pa-4">
        <!-- App Header -->
        <div class="text-center mb-6">
          <h1 class="text-3xl md:text-4xl font-bold text-primary mb-2">
            🎭 Impostor Who?
          </h1>
        </div>

        <!-- Error Alert -->
        <v-alert
          v-if="gameStore.error"
          type="error"
          closable
          class="mb-4"
          @click:close="gameStore.clearError()"
        >
          {{ gameStore.error }}
        </v-alert>

        <!-- Router View -->
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<script setup>
import { useGameStore } from './stores/game'

const gameStore = useGameStore()
</script>

<style>
/* Mobile-first responsive styles */
.v-application {
  font-family: 'Roboto', sans-serif;
}

/* Ensure minimum touch targets */
.v-btn {
  min-height: 44px !important;
}

/* Game-specific styles */
.impostor-reveal {
  animation: pulse 1s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}
</style>
