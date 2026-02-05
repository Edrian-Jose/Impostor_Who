import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { clearSession } from '../utils/device'

export const useGameStore = defineStore('game', () => {
  // Connection state
  const gameCode = ref(null)
  const playerName = ref(null)
  const isHost = ref(false)
  const isConnected = ref(false)

  // Game state (synced from server)
  const players = ref([])
  const phase = ref('lobby')
  const secretWord = ref(null)
  const isImpostor = ref(false)
  const helperClue = ref(null)  // Helper clue for first-turn impostor
  const turnOrder = ref([])
  const currentTurnIndex = ref(0)
  const clues = ref([])
  const votes = ref({})
  const votesCast = ref(0)
  const votesNeeded = ref(0)

  // Result state
  const result = ref(null)

  // Error state
  const error = ref(null)

  // Computed
  const currentPlayer = computed(() => {
    if (turnOrder.value.length > 0 && currentTurnIndex.value < turnOrder.value.length) {
      return turnOrder.value[currentTurnIndex.value]
    }
    return null
  })

  const isMyTurn = computed(() => {
    return currentPlayer.value === playerName.value
  })

  const hasVoted = computed(() => {
    return playerName.value in votes.value
  })

  const playerCount = computed(() => players.value.length)

  // Actions
  function setConnection(code, name, host) {
    gameCode.value = code
    playerName.value = name
    isHost.value = host
    isConnected.value = true
  }

  function updatePlayers(newPlayers) {
    players.value = newPlayers
  }

  function addPlayer(player) {
    const existing = players.value.find(p => p.name === player.name)
    if (!existing) {
      players.value.push(player)
    }
  }

  function removePlayer(name) {
    // Don't actually remove, just mark as disconnected
    const player = players.value.find(p => p.name === name)
    if (player) {
      player.is_connected = false
    }
  }

  function reconnectPlayer(name) {
    // Mark player as connected again
    const player = players.value.find(p => p.name === name)
    if (player) {
      player.is_connected = true
    }
  }

  function handleGameStarted(data) {
    phase.value = data.phase || 'playing'
    secretWord.value = data.secret_word
    isImpostor.value = data.is_impostor
    helperClue.value = data.helper_clue || null
    turnOrder.value = data.turn_order || []
    currentTurnIndex.value = data.current_turn_index || 0

    // Only reset clues/votes if not provided (new game start)
    if (!data.clues) {
      clues.value = []
    }
    if (!data.votes) {
      votes.value = {}
    }
    if (!data.result) {
      result.value = null
    }
  }

  function handleCluesPhaseStarted(data) {
    phase.value = 'clues'
    currentTurnIndex.value = data.current_turn_index || 0
  }

  function handleClueSubmitted(data) {
    clues.value.push({
      player_name: data.player_name,
      text: data.clue
    })
    currentTurnIndex.value = data.current_turn_index
  }

  function handleVotingStarted(data) {
    phase.value = 'voting'
    if (data.clues) {
      clues.value = data.clues
    }
    votesCast.value = 0
    votesNeeded.value = players.value.filter(p => p.is_connected).length
  }

  function handleVoteReceived(data) {
    votesCast.value = data.votes_cast
    votesNeeded.value = data.votes_needed
  }

  function handleGameRevealed(data) {
    phase.value = 'reveal'
    result.value = {
      secretWord: data.secret_word,
      impostorName: data.impostor_name,
      impostorCaught: data.impostor_caught,
      voteResults: data.vote_results,
      winner: data.winner
    }
    votes.value = data.vote_results || {}
  }

  function handleGameReset(data) {
    phase.value = 'lobby'
    secretWord.value = null
    isImpostor.value = false
    helperClue.value = null
    turnOrder.value = []
    currentTurnIndex.value = 0
    clues.value = []
    votes.value = {}
    result.value = null
    if (data.players) {
      players.value = data.players
    }
  }

  function handleGameEnded(data) {
    if (data.message) {
      error.value = data.message
    } else if (data.reason === 'host_disconnected') {
      error.value = 'The host disconnected and did not rejoin. Game ended.'
    } else if (data.reason === 'not_enough_players') {
      error.value = 'Not enough players remaining. Game ended.'
    } else {
      error.value = 'Game ended.'
    }
    reset()
  }

  function handleError(data) {
    error.value = data.message || 'An error occurred'
  }

  function clearError() {
    error.value = null
  }

  function reset() {
    gameCode.value = null
    playerName.value = null
    isHost.value = false
    isConnected.value = false
    players.value = []
    phase.value = 'lobby'
    secretWord.value = null
    isImpostor.value = false
    helperClue.value = null
    turnOrder.value = []
    currentTurnIndex.value = 0
    clues.value = []
    votes.value = {}
    votesCast.value = 0
    votesNeeded.value = 0
    result.value = null

    // Clear session from localStorage
    clearSession()
  }

  return {
    // State
    gameCode,
    playerName,
    isHost,
    isConnected,
    players,
    phase,
    secretWord,
    isImpostor,
    helperClue,
    turnOrder,
    currentTurnIndex,
    clues,
    votes,
    votesCast,
    votesNeeded,
    result,
    error,

    // Computed
    currentPlayer,
    isMyTurn,
    hasVoted,
    playerCount,

    // Actions
    setConnection,
    updatePlayers,
    addPlayer,
    removePlayer,
    reconnectPlayer,
    handleGameStarted,
    handleCluesPhaseStarted,
    handleClueSubmitted,
    handleVotingStarted,
    handleVoteReceived,
    handleGameRevealed,
    handleGameReset,
    handleGameEnded,
    handleError,
    clearError,
    reset,
  }
})
