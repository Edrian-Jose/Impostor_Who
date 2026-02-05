<template>
  <v-card variant="outlined" class="pa-4">
    <h3 class="text-lg font-bold mb-3">
      Players ({{ players.length }}/8)
    </h3>

    <v-list density="compact" class="bg-transparent">
      <v-list-item
        v-for="player in players"
        :key="player.name"
        :class="{
          'opacity-50': !player.is_connected,
          'bg-primary-lighten-4': player.name === currentPlayerName
        }"
        class="rounded mb-1"
      >
        <template #prepend>
          <v-icon
            :color="player.is_connected ? 'success' : 'grey'"
            size="small"
          >
            mdi-circle
          </v-icon>
        </template>

        <v-list-item-title class="font-medium">
          {{ player.name }}
          <span v-if="player.name === currentPlayerName" class="text-primary text-sm">
            (You)
          </span>
        </v-list-item-title>

        <template #append>
          <v-chip
            v-if="player.is_host"
            color="primary"
            size="small"
            label
          >
            Host
          </v-chip>
        </template>
      </v-list-item>
    </v-list>

    <p v-if="players.length < 3" class="text-sm text-gray-500 mt-2">
      Need {{ 3 - players.length }} more player{{ 3 - players.length !== 1 ? 's' : '' }} to start
    </p>
  </v-card>
</template>

<script setup>
defineProps({
  players: {
    type: Array,
    required: true
  },
  currentPlayerName: {
    type: String,
    default: ''
  }
})
</script>
