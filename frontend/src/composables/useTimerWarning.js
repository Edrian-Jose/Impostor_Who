/**
 * Timer Warning Composable (Feature: 002-game-enhancements, US2)
 *
 * Provides audio beep and haptic vibration for timer warnings at 5 seconds remaining.
 * Uses native browser APIs (Web Audio API + Vibration API) with zero dependencies.
 *
 * Tasks: T052-T053
 * See: research.md#1-audiohaptics-for-timer-warnings
 */

export function useTimerWarning() {
  /**
   * T052: Play audio beep using Web Audio API (440Hz tone, 200ms duration)
   */
  function playBeep() {
    try {
      const audioContext = new (window.AudioContext || window.webkitAudioContext)()
      const oscillator = audioContext.createOscillator()
      const gainNode = audioContext.createGain()

      oscillator.connect(gainNode)
      gainNode.connect(audioContext.destination)

      oscillator.frequency.value = 440 // A4 note
      oscillator.type = 'sine'

      gainNode.gain.setValueAtTime(0.3, audioContext.currentTime)
      gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.2)

      oscillator.start(audioContext.currentTime)
      oscillator.stop(audioContext.currentTime + 0.2)
    } catch (e) {
      console.warn('Audio not supported:', e)
    }
  }

  /**
   * T053: Trigger device vibration using Vibration API (200ms pulse)
   */
  function vibrate() {
    if (navigator.vibrate) {
      navigator.vibrate(200)
    } else {
      console.warn('Vibration API not supported on this device')
    }
  }

  return { playBeep, vibrate }
}
