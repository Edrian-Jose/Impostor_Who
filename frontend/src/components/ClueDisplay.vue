<template>
  <v-card variant="outlined" class="pa-4">
    <h3 class="font-bold mb-3">Clues Given</h3>

    <div v-if="clues.length === 0" class="text-gray-500 text-center py-4">
      No clues yet...
    </div>

    <v-list v-else density="compact" class="bg-transparent">
      <v-list-item
        v-for="(clue, index) in clues"
        :key="index"
        class="px-0"
      >
        <template #prepend>
          <v-avatar size="32" color="primary" class="mr-3">
            <span class="text-white text-sm font-bold">
              {{ clue.player_name.charAt(0).toUpperCase() }}
            </span>
          </v-avatar>
        </template>

        <v-list-item-title class="font-medium">
          {{ clue.player_name }}
        </v-list-item-title>

        <v-list-item-subtitle class="text-lg font-bold text-primary">
          "{{ clue.text }}"
        </v-list-item-subtitle>
      </v-list-item>
    </v-list>
  </v-card>
</template>

<script setup>
defineProps({
  clues: {
    type: Array,
    required: true
  }
})
</script>
