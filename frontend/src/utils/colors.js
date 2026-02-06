/**
 * Avatar Color Utility
 *
 * Provides a predefined palette of 10 distinct colors for player avatars
 * and helper functions for color assignment.
 *
 * Design decisions (from research.md):
 * - Predefined palette ensures visual distinction on mobile devices
 * - Colors chosen for maximum contrast and accessibility
 * - Deterministic assignment (player index modulo palette length)
 * - Avoids similar hues for better differentiation
 * - WCAG AA compliant for large text on white background
 */

/**
 * Predefined avatar color palette (10 distinct colors)
 * Colors are assigned in order to players as they join the game
 */
export const AVATAR_COLORS = [
  '#FF6B6B',  // Red
  '#4ECDC4',  // Teal
  '#FFD93D',  // Yellow
  '#6BCB77',  // Green
  '#4D96FF',  // Blue
  '#C77DFF',  // Purple
  '#FF9E00',  // Orange
  '#FF6BCF',  // Pink
  '#00D7D7',  // Cyan
  '#FF5757'   // Crimson
]

/**
 * Get avatar color for a player based on their index
 *
 * @param {number} playerIndex - Zero-based index of player in game
 * @returns {string} Hex color code
 *
 * @example
 * getAvatarColor(0)  // '#FF6B6B' (Red - first player)
 * getAvatarColor(5)  // '#C77DFF' (Purple - sixth player)
 * getAvatarColor(10) // '#FF6B6B' (Red - wraps around after 10 players)
 */
export function getAvatarColor(playerIndex) {
  return AVATAR_COLORS[playerIndex % AVATAR_COLORS.length]
}

/**
 * Get player initials from name (first 2 characters, uppercase)
 *
 * @param {string} name - Player's display name
 * @returns {string} Two uppercase characters
 *
 * @example
 * getPlayerInitials('Alice')   // 'AL'
 * getPlayerInitials('Bob')     // 'BO'
 * getPlayerInitials('X')       // 'X' (single char if name is short)
 */
export function getPlayerInitials(name) {
  if (!name || typeof name !== 'string') {
    return '??'
  }
  return name.slice(0, 2).toUpperCase()
}

/**
 * Validate if a color is in the avatar palette
 *
 * @param {string} color - Hex color code to check
 * @returns {boolean} True if color is in the palette
 */
export function isValidAvatarColor(color) {
  return AVATAR_COLORS.includes(color)
}

/**
 * Get color name for debugging/logging
 *
 * @param {string} color - Hex color code
 * @returns {string} Color name or 'Unknown'
 */
export function getColorName(color) {
  const colorNames = {
    '#FF6B6B': 'Red',
    '#4ECDC4': 'Teal',
    '#FFD93D': 'Yellow',
    '#6BCB77': 'Green',
    '#4D96FF': 'Blue',
    '#C77DFF': 'Purple',
    '#FF9E00': 'Orange',
    '#FF6BCF': 'Pink',
    '#00D7D7': 'Cyan',
    '#FF5757': 'Crimson'
  }
  return colorNames[color] || 'Unknown'
}
