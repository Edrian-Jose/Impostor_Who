/**
 * Game Settings Store (Feature: 002-game-enhancements, US1)
 *
 * Manages host-configured game parameters:
 * - Word category selection
 * - Clue rounds (1-3)
 * - Timers (clue, vote)
 * - Scoring toggle
 *
 * Tasks: T019-T021
 *
 * Note: This store manages state only. WebSocket sending is done via
 * the useWebSocket composable's send() function in components.
 */

import { defineStore } from 'pinia'

export const useGameSettingsStore = defineStore('gameSettings', {
  state: () => ({
    // T019: State fields
    category: 'Food',  // Food, Animals, Movies, Objects, Sports, Custom
    customWords: null, // Array of custom words (if category === 'Custom')
    clueRounds: 1,     // Number of clue rounds (1, 2, or 3)
    clueTimer: 'Off',  // Clue time limit: Off, 10s, 15s, 30s
    voteTimer: '60s',  // Vote time limit: 30s, 60s, 90s, Unlimited
    scoringEnabled: false // Enable/disable scoring system
  }),

  getters: {
    /**
     * Get settings object for WebSocket transmission
     */
    settingsPayload: (state) => ({
      category: state.category,
      customWords: state.category === 'Custom' ? state.customWords : null,
      clueRounds: state.clueRounds,
      clueTimer: state.clueTimer,
      voteTimer: state.voteTimer,
      scoringEnabled: state.scoringEnabled
    })
  },

  actions: {

    /**
     * T021: Receive settings_updated broadcast from backend
     * Updates local state when host changes settings
     */
    applySettingsUpdate(settings) {
      this.category = settings.category || 'Food'
      this.customWords = settings.customWords || null
      this.clueRounds = settings.clueRounds || 1
      this.clueTimer = settings.clueTimer || 'Off'
      this.voteTimer = settings.voteTimer || '60s'
      this.scoringEnabled = settings.scoringEnabled || false
    },

    /**
     * T039: Clear custom words when changing category from Custom to other
     */
    setCategory(newCategory) {
      const oldCategory = this.category
      this.category = newCategory

      // Clear custom words if switching away from Custom
      if (oldCategory === 'Custom' && newCategory !== 'Custom') {
        this.customWords = null
      }
    },

    /**
     * Reset to default settings (for new game)
     */
    reset() {
      this.category = 'Food'
      this.customWords = null
      this.clueRounds = 1
      this.clueTimer = 'Off'
      this.voteTimer = '60s'
      this.scoringEnabled = false
    }
  }
})
