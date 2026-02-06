/**
 * Clue Timer Composable (Feature: 002-game-enhancements, US2)
 *
 * Manages client-side countdown timer with server synchronization.
 * Displays smooth countdown while syncing with server ticks every 1 second.
 *
 * Tasks: T054-T058
 * See: research.md#6-timer-synchronization-strategy
 */

import { ref } from 'vue'
import { useTimerWarning } from './useTimerWarning'

export function useClueTimer() {
  const remaining = ref(0)
  const isActive = ref(false)
  const hasWarned = ref(false)
  let localInterval = null

  const { playBeep, vibrate } = useTimerWarning()

  /**
   * T055: Start local countdown timer from given duration
   */
  function startTimer(duration) {
    remaining.value = duration
    isActive.value = true
    hasWarned.value = false

    console.log(`[DEBUG] Starting timer: ${duration}s`)

    // Local countdown for smooth display (updates every second)
    localInterval = setInterval(() => {
      if (remaining.value > 0) {
        remaining.value -= 1

        // T058: Warning at 5 seconds remaining
        if (remaining.value === 5 && !hasWarned.value) {
          console.log('[DEBUG] Timer warning: 5 seconds remaining')
          playBeep()
          vibrate()
          hasWarned.value = true
        }
      }
    }, 1000)
  }

  /**
   * T056: Sync timer with server tick events (correct any drift)
   */
  function syncTimer(serverRemaining) {
    // Only sync if timer is active
    if (!isActive.value) {
      return
    }

    // Detect significant drift (>1 second difference)
    const drift = Math.abs(remaining.value - serverRemaining)
    if (drift > 1) {
      console.log(`[DEBUG] Timer drift detected: ${drift}s, syncing to ${serverRemaining}s`)
      remaining.value = serverRemaining
    }

    // If server says time's up, stop timer
    if (serverRemaining === 0) {
      stopTimer()
    }
  }

  /**
   * T057: Stop and reset timer
   */
  function stopTimer() {
    if (localInterval) {
      clearInterval(localInterval)
      localInterval = null
    }
    isActive.value = false
    remaining.value = 0
    hasWarned.value = false
  }

  return {
    remaining,
    isActive,
    hasWarned,
    startTimer,
    syncTimer,
    stopTimer
  }
}
