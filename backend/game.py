"""Game logic for Impostor Who? - create, join, start, clue, vote, reveal."""

import random
import string
import socket
import asyncio
from typing import Optional
from datetime import datetime, timedelta
from fastapi import WebSocket

from models import GameSession, Player, Clue, GamePhase
from words import get_random_word, get_helper_clue
import database as db


# In-memory game storage (cache)
games: dict[str, GameSession] = {}

# WebSocket connections: game_code -> {player_name -> WebSocket}
connections: dict[str, dict[str, WebSocket]] = {}

# Disconnection timestamps: game_code -> {player_name -> datetime}
disconnection_times: dict[str, dict[str, datetime]] = {}

# Timeout settings
DISCONNECTION_TIMEOUT = 30  # seconds


def generate_game_code() -> str:
    """Generate a unique 4-letter game code."""
    while True:
        code = ''.join(random.choices(string.ascii_uppercase, k=4))
        if code not in games:
            return code


def get_host_ip() -> str:
    """Get the local IP address of the host machine."""
    try:
        # Create a socket to determine the local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def create_game(host_name: str, host_ip: str, device_id: str) -> GameSession:
    """Create a new game session."""
    code = generate_game_code()
    host = Player(name=host_name, ip_address=host_ip, device_id=device_id, is_host=True)

    game = GameSession(
        code=code,
        host_name=host_name,
        players=[host],
    )

    games[code] = game
    connections[code] = {}
    disconnection_times[code] = {}

    # Persist to database
    db.save_game(game)

    return game


def get_game(code: str) -> Optional[GameSession]:
    """Get a game by code (memory cache first, then database)."""
    code = code.upper()

    # Check memory cache first
    if code in games:
        return games[code]

    # Load from database
    game = db.load_game(code)
    if game:
        games[code] = game

    return game


def can_join_game(code: str, player_name: str, device_id: str = None) -> tuple[bool, str, Optional[Player]]:
    """
    Check if a player can join a game.

    Returns:
        Tuple of (can_join, error_message, existing_player_if_reconnecting)
    """
    game = get_game(code)

    if not game:
        return False, "Game not found", None

    # Check if device is reconnecting
    if device_id:
        existing_player = game.get_player_by_device(device_id)
        if existing_player:
            # Reconnection allowed at any phase
            return True, "", existing_player

    # New player joining
    if game.phase != GamePhase.LOBBY:
        return False, "Game already in progress", None

    if len(game.players) >= 8:
        return False, "Game is full", None

    if any(p.name.lower() == player_name.lower() for p in game.players):
        return False, "Name already taken", None

    return True, "", None


def add_player(code: str, player_name: str, player_ip: str, device_id: str) -> Optional[Player]:
    """Add a player to a game."""
    game = get_game(code)
    if not game:
        return None

    player = Player(name=player_name, ip_address=player_ip, device_id=device_id)
    game.players.append(player)

    # Persist to database
    db.save_game(game)

    return player


def rejoin_player(code: str, device_id: str) -> Optional[Player]:
    """Reconnect an existing player by device ID."""
    game = get_game(code)
    if not game:
        return None

    player = game.get_player_by_device(device_id)
    if player:
        player.is_connected = True

        # Clear disconnection timer
        if code in disconnection_times and player.name in disconnection_times[code]:
            del disconnection_times[code][player.name]

        # Persist to database
        db.save_game(game)

        return player

    return None


def remove_player(code: str, player_name: str) -> bool:
    """Remove a player from a game."""
    game = get_game(code)
    if not game:
        return False

    game.players = [p for p in game.players if p.name != player_name]

    # Remove WebSocket connection
    if code in connections and player_name in connections[code]:
        del connections[code][player_name]

    return True


def start_game(code: str) -> tuple[bool, str]:
    """
    Start the game.

    Returns:
        Tuple of (success, error_message)
    """
    game = get_game(code)
    if not game:
        return False, "Game not found"

    if game.phase != GamePhase.LOBBY:
        return False, "Game already started"

    if len(game.players) < 3:
        return False, "Need at least 3 players"

    if len(game.players) > 8:
        return False, "Too many players (max 8)"

    # Select impostor randomly
    impostor = random.choice(game.players)
    impostor.is_impostor = True
    game.impostor_name = impostor.name

    # Select secret word
    _, word = get_random_word()
    game.secret_word = word

    # Randomize turn order
    player_names = [p.name for p in game.players]
    random.shuffle(player_names)
    game.turn_order = player_names
    game.current_turn_index = 0

    # Check if impostor goes first - if so, give them a helper clue
    if game.turn_order[0] == game.impostor_name:
        game.helper_clue = get_helper_clue(word)
    else:
        game.helper_clue = None

    # Update phase
    game.phase = GamePhase.PLAYING

    # Persist to database
    db.save_game(game)

    return True, ""


def is_clue_duplicate_or_partial(new_clue: str, existing_clues: list[str], forbidden_words: list[str] = None) -> tuple[bool, str]:
    """
    Check if a clue is duplicate or contains/is contained by existing clues.

    Args:
        new_clue: The clue to validate
        existing_clues: List of already submitted clues
        forbidden_words: Additional forbidden words (e.g., helper clue)

    Returns:
        Tuple of (is_invalid, error_message)
    """
    new_lower = new_clue.lower().strip()

    # Split new clue into words
    new_words = new_lower.split()

    # Check against existing clues
    for existing in existing_clues:
        existing_lower = existing.lower().strip()
        existing_words = existing_lower.split()

        # Exact match
        if new_lower == existing_lower:
            return True, f"This clue was already used by another player"

        # Check if new clue contains any word from existing clue
        for word in existing_words:
            if word in new_words:
                return True, f"'{word}' was already part of another clue"

        # Check if existing clue contains any word from new clue
        for word in new_words:
            if word in existing_words:
                return True, f"'{word}' was already part of another clue"

        # Check substring matches (e.g., "moon" in "moonlight")
        for word in new_words:
            for ex_word in existing_words:
                if word in ex_word or ex_word in word:
                    return True, f"'{word}' overlaps with previous clue '{ex_word}'"

    # Check against forbidden words (helper clue)
    if forbidden_words:
        for forbidden in forbidden_words:
            forbidden_lower = forbidden.lower().strip()
            forbidden_words_list = forbidden_lower.split()

            for word in new_words:
                if word == forbidden_lower:
                    return True, f"You cannot use the helper clue itself"

                for forbidden_word in forbidden_words_list:
                    if word in forbidden_word or forbidden_word in word:
                        return True, f"'{word}' is part of your helper clue"

    return False, ""


def submit_clue(code: str, player_name: str, clue_text: str) -> tuple[bool, str]:
    """
    Submit a clue from a player.

    Returns:
        Tuple of (success, error_message)
    """
    game = get_game(code)
    if not game:
        return False, "Game not found"

    if game.phase != GamePhase.CLUES:
        return False, "Not in clue phase"

    current_player = game.get_current_turn_player()
    if current_player != player_name:
        return False, "Not your turn"

    if not clue_text or not clue_text.strip():
        return False, "Clue cannot be empty"

    # Check for duplicate or partial clues
    existing_clue_texts = [c.text for c in game.clues]

    # Add helper clue to forbidden list if this player is impostor
    forbidden = []
    player = game.get_player(player_name)
    if player and player.is_impostor and game.helper_clue:
        forbidden.append(game.helper_clue)

    is_invalid, error = is_clue_duplicate_or_partial(
        clue_text.strip(),
        existing_clue_texts,
        forbidden
    )

    if is_invalid:
        return False, error

    # Non-impostors cannot use the secret word or its parts
    if player and not player.is_impostor and game.secret_word:
        clue_lower = clue_text.strip().lower()
        word_lower = game.secret_word.lower()
        clue_words = clue_lower.split()

        # Check if clue contains the secret word
        if word_lower in clue_words:
            return False, "You cannot use the secret word in your clue!"

        # Check if any clue word contains the secret word or vice versa
        for clue_word in clue_words:
            if word_lower in clue_word or clue_word in word_lower:
                return False, f"Your clue contains part of the secret word!"

    # Add clue
    clue = Clue(player_name=player_name, text=clue_text.strip())
    game.clues.append(clue)

    # Advance turn
    game.current_turn_index += 1

    # Check if all clues submitted
    if game.all_clues_submitted():
        game.phase = GamePhase.VOTING

    # Persist to database
    db.save_game(game)

    return True, ""


def cast_vote(code: str, voter_name: str, target_name: str) -> tuple[bool, str]:
    """
    Cast a vote for the suspected impostor.

    Returns:
        Tuple of (success, error_message)
    """
    game = get_game(code)
    if not game:
        return False, "Game not found"

    if game.phase != GamePhase.VOTING:
        return False, "Not in voting phase"

    if voter_name == target_name:
        return False, "Cannot vote for yourself"

    if voter_name in game.votes:
        return False, "Already voted"

    # Verify target is a valid player
    if not any(p.name == target_name for p in game.players):
        return False, "Invalid vote target"

    game.votes[voter_name] = target_name

    # Check if all votes cast
    if game.all_votes_cast():
        game.phase = GamePhase.REVEAL

    # Persist to database
    db.save_game(game)

    return True, ""


def end_voting(code: str, player_name: str) -> tuple[bool, str]:
    """
    Force end voting (host only).

    Returns:
        Tuple of (success, error_message)
    """
    game = get_game(code)
    if not game:
        return False, "Game not found"

    if game.phase != GamePhase.VOTING:
        return False, "Not in voting phase"

    player = game.get_player(player_name)
    if not player or not player.is_host:
        return False, "Only host can end voting"

    game.phase = GamePhase.REVEAL

    # Persist to database
    db.save_game(game)

    return True, ""


def calculate_winner(code: str) -> dict:
    """
    Calculate the game winner based on votes.

    Returns:
        Dict with winner info
    """
    game = get_game(code)
    if not game:
        return {}

    # Count votes
    vote_counts = {}
    for player in game.players:
        vote_counts[player.name] = 0

    for target in game.votes.values():
        if target in vote_counts:
            vote_counts[target] += 1

    # Find max votes
    max_votes = max(vote_counts.values()) if vote_counts else 0
    players_with_max = [name for name, count in vote_counts.items() if count == max_votes]

    # Determine winner (ties favor impostor)
    impostor_caught = (
        len(players_with_max) == 1 and
        players_with_max[0] == game.impostor_name
    )

    winner = "players" if impostor_caught else "impostor"

    return {
        "secret_word": game.secret_word,
        "impostor_name": game.impostor_name,
        "impostor_caught": impostor_caught,
        "vote_results": vote_counts,
        "winner": winner,
    }


def play_again(code: str, player_name: str) -> tuple[bool, str]:
    """
    Reset the game to lobby (host only).

    Returns:
        Tuple of (success, error_message)
    """
    game = get_game(code)
    if not game:
        return False, "Game not found"

    player = game.get_player(player_name)
    if not player or not player.is_host:
        return False, "Only host can restart game"

    # Reset game state but keep players
    game.phase = GamePhase.LOBBY
    game.secret_word = None
    game.impostor_name = None
    game.turn_order = []
    game.current_turn_index = 0
    game.clues = []
    game.votes = {}

    # Reset impostor status for all players
    for p in game.players:
        p.is_impostor = False

    # Persist to database
    db.save_game(game)

    return True, ""


def delete_game(code: str) -> bool:
    """Delete a game and clean up connections."""
    if code in games:
        del games[code]
    if code in connections:
        del connections[code]
    if code in disconnection_times:
        del disconnection_times[code]

    # Delete from database
    db.delete_game(code)

    return True


def set_player_connected(code: str, player_name: str, connected: bool) -> None:
    """Set player connection status."""
    game = get_game(code)
    if game:
        player = game.get_player(player_name)
        if player:
            player.is_connected = connected

            if not connected:
                # Start disconnection timer
                if code not in disconnection_times:
                    disconnection_times[code] = {}
                disconnection_times[code][player_name] = datetime.now()

            # Persist to database
            db.save_game(game)


def get_connected_player_count(code: str) -> int:
    """Get count of connected players."""
    game = get_game(code)
    if game:
        return sum(1 for p in game.players if p.is_connected)
    return 0


def check_disconnection_timeouts(code: str) -> list[str]:
    """
    Check for players who have been disconnected > 30 seconds.

    Returns:
        List of player names to permanently remove
    """
    if code not in disconnection_times:
        return []

    now = datetime.now()
    timeout_threshold = timedelta(seconds=DISCONNECTION_TIMEOUT)
    timed_out_players = []

    for player_name, disconnect_time in list(disconnection_times[code].items()):
        if now - disconnect_time > timeout_threshold:
            timed_out_players.append(player_name)

    return timed_out_players


def remove_timed_out_players(code: str, player_names: list[str]) -> bool:
    """
    Permanently remove players who timed out.

    Returns:
        True if game should end (< 3 players remain)
    """
    game = get_game(code)
    if not game:
        return False

    for player_name in player_names:
        game.players = [p for p in game.players if p.name != player_name]

        # Clean up disconnection tracking
        if code in disconnection_times and player_name in disconnection_times[code]:
            del disconnection_times[code][player_name]

    # Persist to database
    db.save_game(game)

    # Check if game should end
    connected_count = sum(1 for p in game.players if p.is_connected)
    return connected_count < 3


def should_skip_current_turn(code: str) -> bool:
    """
    Check if current turn player is disconnected for > 30s.

    Returns:
        True if turn should be skipped
    """
    game = get_game(code)
    if not game or game.phase != GamePhase.CLUES:
        return False

    current_player_name = game.get_current_turn_player()
    if not current_player_name:
        return False

    player = game.get_player(current_player_name)
    if not player or player.is_connected:
        return False

    # Check if disconnected long enough
    if code not in disconnection_times or current_player_name not in disconnection_times[code]:
        return False

    now = datetime.now()
    disconnect_time = disconnection_times[code][current_player_name]
    return (now - disconnect_time).total_seconds() >= DISCONNECTION_TIMEOUT


def skip_disconnected_turn(code: str) -> tuple[bool, str]:
    """
    Skip turn of disconnected player.

    Returns:
        Tuple of (success, next_player_name)
    """
    game = get_game(code)
    if not game:
        return False, ""

    current_player_name = game.get_current_turn_player()

    # Add placeholder clue
    clue = Clue(player_name=current_player_name, text="(disconnected)")
    game.clues.append(clue)

    # Advance turn
    game.current_turn_index += 1

    # Check if all clues submitted
    if game.all_clues_submitted():
        game.phase = GamePhase.VOTING

    # Persist to database
    db.save_game(game)

    next_player = game.get_current_turn_player()
    return True, next_player or ""
