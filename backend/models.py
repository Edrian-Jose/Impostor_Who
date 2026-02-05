"""Pydantic models for Impostor Who? game state."""

from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel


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


class Clue(BaseModel):
    """A hint given by a player during the clue round."""
    player_name: str
    text: str
    submitted_at: datetime = None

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

    def __init__(self, **data):
        if 'created_at' not in data or data['created_at'] is None:
            data['created_at'] = datetime.now()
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
        """Check if all players have submitted clues."""
        return len(self.clues) >= len(self.players)

    def all_votes_cast(self) -> bool:
        """Check if all connected players have voted."""
        connected_players = [p.name for p in self.players if p.is_connected]
        return all(name in self.votes for name in connected_players)
