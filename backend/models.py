"""Pydantic models for Impostor Who? game state."""

from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel
import time


class GamePhase(str, Enum):
    """Game phase enum."""
    LOBBY = "lobby"
    PLAYING = "playing"
    CLUES = "clues"
    VOTING = "voting"
    REVEAL = "reveal"


class Player(BaseModel):
    """A participant in the game."""
    name: str
    ip_address: str
    device_id: str  # Unique device identifier for reconnection
    is_host: bool = False
    is_impostor: bool = False
    is_connected: bool = True


class GameSettings(BaseModel):
    """Host-configured game parameters (Feature: 002-game-enhancements, US1)."""
    category: str = "Food"  # Food, Animals, Movies, Objects, Sports, or Custom
    custom_words: Optional[list[str]] = None  # Required if category == "Custom"
    clue_rounds: int = 1  # Number of clue rounds (1, 2, or 3)
    clue_timer: str = "Off"  # Clue time limit: Off, 10s, 15s, 30s
    vote_timer: str = "60s"  # Vote time limit: 30s, 60s, 90s, Unlimited
    scoring_enabled: bool = False  # Enable/disable scoring system


class ClueTimer(BaseModel):
    """
    Server-authoritative countdown timer for clue phase (Feature: 002-game-enhancements, US2).

    Tasks: T040-T041
    """
    duration: int  # Timer duration in seconds (10, 15, or 30)
    started_at: float  # Unix timestamp when timer started
    current_player_name: str  # Player whose turn is being timed

    def get_remaining_time(self) -> int:
        """
        T041: Calculate remaining seconds.

        Returns:
            Seconds remaining (0 or positive integer)
        """
        elapsed = time.time() - self.started_at
        remaining = self.duration - int(elapsed)
        return max(0, remaining)


class Clue(BaseModel):
    """A hint given by a player during the clue round."""
    player_name: str
    text: str
    submitted_at: datetime = None
    round_number: int = 1  # T091: Track which round this clue was given in (Feature: 002-game-enhancements, US4)

    def __init__(self, **data):
        if 'submitted_at' not in data or data['submitted_at'] is None:
            data['submitted_at'] = datetime.now()
        super().__init__(**data)


class GameSession(BaseModel):
    """Represents an active game session."""
    code: str
    host_name: str
    players: list[Player] = []
    phase: GamePhase = GamePhase.LOBBY
    secret_word: Optional[str] = None
    impostor_name: Optional[str] = None
    helper_clue: Optional[str] = None  # Helper clue for first-turn impostor
    turn_order: list[str] = []
    current_turn_index: int = 0
    clues: list[Clue] = []
    votes: dict[str, str] = {}  # voter_name -> voted_for_name
    created_at: datetime = None
    # Feature: 002-game-enhancements (US1 - Game Settings)
    settings: GameSettings = None  # Host-configured game parameters
    current_round: int = 1  # Current clue round (1 to total_rounds)
    total_rounds: int = 1  # Total rounds configured (synced with settings.clue_rounds)
    # Feature: 002-game-enhancements (US2 - Clue Timer)
    clue_timer: Optional[ClueTimer] = None  # Active timer state (None when not timing)

    def __init__(self, **data):
        if 'created_at' not in data or data['created_at'] is None:
            data['created_at'] = datetime.now()
        # Initialize settings with defaults if not provided
        if 'settings' not in data or data['settings'] is None:
            data['settings'] = GameSettings()
        super().__init__(**data)

    def get_player(self, name: str) -> Optional[Player]:
        """Get player by name."""
        for player in self.players:
            if player.name == name:
                return player
        return None

    def get_player_by_device(self, device_id: str) -> Optional[Player]:
        """Get player by device ID."""
        for player in self.players:
            if player.device_id == device_id:
                return player
        return None

    def get_current_turn_player(self) -> Optional[str]:
        """Get the name of the player whose turn it is."""
        if self.turn_order and 0 <= self.current_turn_index < len(self.turn_order):
            return self.turn_order[self.current_turn_index]
        return None

    def all_clues_submitted(self) -> bool:
        """Check if all players have submitted clues for the current round (Feature: 002)."""
        expected_clues = self.current_round * len(self.players)
        return len(self.clues) >= expected_clues

    def all_votes_cast(self) -> bool:
        """Check if all connected players have voted."""
        connected_players = [p.name for p in self.players if p.is_connected]
        return all(name in self.votes for name in connected_players)
