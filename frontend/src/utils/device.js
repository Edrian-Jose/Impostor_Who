/**
 * Device identification utilities for reconnection support.
 */

const DEVICE_ID_KEY = 'impostor_who_device_id'

/**
 * Get or create a unique device ID stored in localStorage.
 * @returns {string} UUID-like device identifier
 */
export function getDeviceId() {
  let deviceId = localStorage.getItem(DEVICE_ID_KEY)

  if (!deviceId) {
    deviceId = generateDeviceId()
    localStorage.setItem(DEVICE_ID_KEY, deviceId)
  }

  return deviceId
}

/**
 * Generate a unique device ID (UUID v4-like).
 * @returns {string} Random UUID
 */
function generateDeviceId() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    const r = Math.random() * 16 | 0
    const v = c === 'x' ? r : (r & 0x3 | 0x8)
    return v.toString(16)
  })
}

/**
 * Clear device ID (useful for testing or logout).
 */
export function clearDeviceId() {
  localStorage.removeItem(DEVICE_ID_KEY)
}

/**
 * Store game session info for reconnection.
 * @param {string} gameCode
 * @param {string} playerName
 */
export function storeSession(gameCode, playerName) {
  localStorage.setItem('last_game_code', gameCode)
  localStorage.setItem('last_player_name', playerName)
}

/**
 * Get last session info (if any).
 * @returns {object|null} {gameCode, playerName} or null
 */
export function getLastSession() {
  const gameCode = localStorage.getItem('last_game_code')
  const playerName = localStorage.getItem('last_player_name')

  if (gameCode && playerName) {
    return { gameCode, playerName }
  }

  return null
}

/**
 * Clear session info.
 */
export function clearSession() {
  localStorage.removeItem('last_game_code')
  localStorage.removeItem('last_player_name')
}
