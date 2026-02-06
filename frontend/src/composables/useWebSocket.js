import { ref } from 'vue'
import { useGameStore } from '../stores/game'
import { useGameSettingsStore } from '../stores/gameSettingsStore'

const socket = ref(null)
const isConnecting = ref(false)
const messageHandlers = ref(new Map())

export function useWebSocket() {
  const gameStore = useGameStore()
  const settingsStore = useGameSettingsStore()

  function connect(gameCode, playerName, deviceId) {
    return new Promise((resolve, reject) => {
      if (socket.value && socket.value.readyState === WebSocket.OPEN) {
        resolve()
        return
      }

      isConnecting.value = true

      // Determine WebSocket URL based on environment
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
      const host = window.location.host
      const wsUrl = `${protocol}//${host}/ws/${gameCode}/${playerName}?device_id=${deviceId}`

      socket.value = new WebSocket(wsUrl)

      socket.value.onopen = () => {
        isConnecting.value = false
        console.log('WebSocket connected')
        resolve()
      }

      socket.value.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data)
          handleMessage(message)
        } catch (e) {
          console.error('Failed to parse message:', e)
        }
      }

      socket.value.onerror = (error) => {
        isConnecting.value = false
        console.error('WebSocket error:', error)
        reject(error)
      }

      socket.value.onclose = (event) => {
        isConnecting.value = false
        console.log('WebSocket closed:', event.code, event.reason)

        if (event.code !== 1000) {
          // Abnormal close
          gameStore.handleError({ message: event.reason || 'Connection lost' })
        }
      }
    })
  }

  function handleMessage(message) {
    const { type, payload } = message
    console.log('Received:', type, payload)

    switch (type) {
      case 'connected':
        gameStore.setConnection(payload.game_code, payload.player_name, payload.is_host)
        gameStore.updatePlayers(payload.players)

        // T018: Load settings from connection payload
        if (payload.settings) {
          settingsStore.applySettingsUpdate(payload.settings)
        }

        // Handle reconnection state restoration
        if (payload.is_reconnecting && payload.phase !== 'lobby') {
          gameStore.handleGameStarted({
            phase: payload.phase,
            secret_word: payload.secret_word,
            is_impostor: payload.is_impostor,
            turn_order: payload.turn_order,
            current_turn_index: payload.current_turn_index
          })

          if (payload.clues) {
            gameStore.clues = payload.clues
          }

          if (payload.result) {
            gameStore.handleGameRevealed({
              phase: 'reveal',
              ...payload.result
            })
          }
        }

        // Call custom handlers
        if (messageHandlers.value.has('connected')) {
          messageHandlers.value.get('connected').forEach(handler => handler(payload))
        }
        break

      case 'player_reconnected':
        gameStore.reconnectPlayer(payload.player_name)
        break

      case 'player_joined':
        gameStore.addPlayer(payload.player)
        break

      case 'player_left':
        gameStore.removePlayer(payload.player_name)

        // Show alert if host disconnected
        if (payload.is_host) {
          gameStore.handleError({
            message: 'Host disconnected. They have 30 seconds to rejoin or the game will end.'
          })
        }
        break

      case 'player_removed':
        // Player permanently removed after timeout
        gameStore.players = gameStore.players.filter(p => p.name !== payload.player_name)
        break

      case 'game_started':
        gameStore.handleGameStarted(payload)
        break

      case 'clues_phase_started':
        gameStore.handleCluesPhaseStarted(payload)
        break

      case 'clue_submitted':
        gameStore.handleClueSubmitted(payload)
        break

      case 'voting_started':
        gameStore.handleVotingStarted(payload)
        break

      case 'vote_received':
        gameStore.handleVoteReceived(payload)
        break

      case 'game_revealed':
        gameStore.handleGameRevealed(payload)
        break

      case 'game_reset':
        gameStore.handleGameReset(payload)
        break

      case 'game_ended':
        // Enhanced messaging for different end reasons
        if (payload.reason === 'host_disconnected') {
          gameStore.handleGameEnded({ message: 'Host disconnected and did not rejoin. Game ended.' })
        } else if (payload.reason === 'not_enough_players') {
          gameStore.handleGameEnded({ message: 'Not enough players remaining. Game ended.' })
        } else {
          gameStore.handleGameEnded(payload)
        }
        break

      case 'error':
        gameStore.handleError(payload)
        // Call custom error handlers
        if (messageHandlers.value.has('error')) {
          messageHandlers.value.get('error').forEach(handler => handler(payload))
        }
        break

      case 'settings_updated':
        // T017, T034: Handle settings updates from host
        settingsStore.applySettingsUpdate(payload.settings)
        // Call custom handlers (for toast notifications)
        if (messageHandlers.value.has('settings_updated')) {
          messageHandlers.value.get('settings_updated').forEach(handler => handler(payload))
        }
        break

      default:
        console.warn('Unknown message type:', type)
        // Call custom handlers for unknown types
        if (messageHandlers.value.has(type)) {
          messageHandlers.value.get(type).forEach(handler => handler(payload))
        }
    }
  }

  function onMessage(messageType, handler) {
    if (!messageHandlers.value.has(messageType)) {
      messageHandlers.value.set(messageType, [])
    }
    messageHandlers.value.get(messageType).push(handler)
  }

  function send(type, payload = {}) {
    if (socket.value && socket.value.readyState === WebSocket.OPEN) {
      socket.value.send(JSON.stringify({ type, payload }))
    } else {
      console.error('WebSocket not connected')
    }
  }

  function disconnect() {
    if (socket.value) {
      socket.value.close(1000, 'User disconnected')
      socket.value = null
    }
  }

  // Game actions
  function startGame() {
    send('start_game', {})
  }

  function submitClue(clue) {
    send('submit_clue', { clue })
  }

  function castVote(targetName) {
    send('cast_vote', { target_name: targetName })
  }

  function endVoting() {
    send('end_voting', {})
  }

  function playAgain() {
    send('play_again', {})
  }

  return {
    socket,
    isConnecting,
    connect,
    send,
    disconnect,
    onMessage,
    startGame,
    submitClue,
    castVote,
    endVoting,
    playAgain,
  }
}
