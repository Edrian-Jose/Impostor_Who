"""SQLite persistence for game state."""

import sqlite3
import json
from typing import Optional
from models import GameSession, Player, Clue, GamePhase, GameSettings
from datetime import datetime


DB_PATH = "impostor_who.db"


def init_db():
    """Initialize database schema."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS games (
            code TEXT PRIMARY KEY,
            host_name TEXT NOT NULL,
            phase TEXT NOT NULL,
            secret_word TEXT,
            impostor_name TEXT,
            helper_clue TEXT,
            turn_order TEXT,
            current_turn_index INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            settings TEXT,
            current_round INTEGER DEFAULT 1,
            total_rounds INTEGER DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            game_code TEXT NOT NULL,
            name TEXT NOT NULL,
            ip_address TEXT NOT NULL,
            device_id TEXT NOT NULL,
            is_host INTEGER NOT NULL,
            is_impostor INTEGER NOT NULL,
            is_connected INTEGER NOT NULL,
            PRIMARY KEY (game_code, name),
            FOREIGN KEY (game_code) REFERENCES games(code) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_code TEXT NOT NULL,
            player_name TEXT NOT NULL,
            text TEXT NOT NULL,
            submitted_at TEXT NOT NULL,
            FOREIGN KEY (game_code) REFERENCES games(code) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS votes (
            game_code TEXT NOT NULL,
            voter_name TEXT NOT NULL,
            target_name TEXT NOT NULL,
            PRIMARY KEY (game_code, voter_name),
            FOREIGN KEY (game_code) REFERENCES games(code) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def migrate_database():
    """
    Migrate existing database to add new columns for game enhancements (Feature: 002).

    Adds: settings (JSON), current_round, total_rounds to games table.
    Safe to run multiple times (uses ALTER TABLE IF NOT EXISTS pattern).
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Check if columns already exist
    cursor.execute("PRAGMA table_info(games)")
    columns = {row[1] for row in cursor.fetchall()}

    # Add settings column if it doesn't exist
    if 'settings' not in columns:
        default_settings = json.dumps(GameSettings().model_dump())
        cursor.execute(f"""
            ALTER TABLE games ADD COLUMN settings TEXT DEFAULT '{default_settings}'
        """)
        # Update existing games with default settings
        cursor.execute("""
            UPDATE games SET settings = ? WHERE settings IS NULL
        """, (default_settings,))

    # Add current_round column if it doesn't exist
    if 'current_round' not in columns:
        cursor.execute("""
            ALTER TABLE games ADD COLUMN current_round INTEGER DEFAULT 1
        """)

    # Add total_rounds column if it doesn't exist
    if 'total_rounds' not in columns:
        cursor.execute("""
            ALTER TABLE games ADD COLUMN total_rounds INTEGER DEFAULT 1
        """)

    conn.commit()
    conn.close()


def save_game(game: GameSession):
    """Save or update game state."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Save game
    cursor.execute("""
        INSERT OR REPLACE INTO games (
            code, host_name, phase, secret_word, impostor_name, helper_clue,
            turn_order, current_turn_index, created_at, updated_at,
            settings, current_round, total_rounds
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        game.code,
        game.host_name,
        game.phase.value,
        game.secret_word,
        game.impostor_name,
        game.helper_clue,
        json.dumps(game.turn_order),
        game.current_turn_index,
        game.created_at.isoformat() if game.created_at else datetime.now().isoformat(),
        datetime.now().isoformat(),
        json.dumps(game.settings.model_dump()) if game.settings else json.dumps(GameSettings().model_dump()),
        game.current_round,
        game.total_rounds
    ))

    # Clear and save players
    cursor.execute("DELETE FROM players WHERE game_code = ?", (game.code,))
    for player in game.players:
        cursor.execute("""
            INSERT INTO players (
                game_code, name, ip_address, device_id,
                is_host, is_impostor, is_connected
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            game.code,
            player.name,
            player.ip_address,
            player.device_id,
            1 if player.is_host else 0,
            1 if player.is_impostor else 0,
            1 if player.is_connected else 0
        ))

    # Clear and save clues
    cursor.execute("DELETE FROM clues WHERE game_code = ?", (game.code,))
    for clue in game.clues:
        cursor.execute("""
            INSERT INTO clues (game_code, player_name, text, submitted_at)
            VALUES (?, ?, ?, ?)
        """, (
            game.code,
            clue.player_name,
            clue.text,
            clue.submitted_at.isoformat() if clue.submitted_at else datetime.now().isoformat()
        ))

    # Clear and save votes
    cursor.execute("DELETE FROM votes WHERE game_code = ?", (game.code,))
    for voter, target in game.votes.items():
        cursor.execute("""
            INSERT INTO votes (game_code, voter_name, target_name)
            VALUES (?, ?, ?)
        """, (game.code, voter, target))

    conn.commit()
    conn.close()


def load_game(code: str) -> Optional[GameSession]:
    """Load game from database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Load game
    cursor.execute("SELECT * FROM games WHERE code = ?", (code,))
    game_row = cursor.fetchone()
    if not game_row:
        conn.close()
        return None

    # Load players
    cursor.execute("SELECT * FROM players WHERE game_code = ?", (code,))
    player_rows = cursor.fetchall()

    # Load clues
    cursor.execute("SELECT * FROM clues WHERE game_code = ?", (code,))
    clue_rows = cursor.fetchall()

    # Load votes
    cursor.execute("SELECT voter_name, target_name FROM votes WHERE game_code = ?", (code,))
    vote_rows = cursor.fetchall()

    conn.close()

    # Reconstruct game
    players = [
        Player(
            name=row[1],
            ip_address=row[2],
            device_id=row[3],
            is_host=bool(row[4]),
            is_impostor=bool(row[5]),
            is_connected=bool(row[6])
        )
        for row in player_rows
    ]

    clues = [
        Clue(
            player_name=row[2],
            text=row[3],
            submitted_at=datetime.fromisoformat(row[4])
        )
        for row in clue_rows
    ]

    votes = {row[0]: row[1] for row in vote_rows}

    # Parse settings (index 10), current_round (index 11), total_rounds (index 12)
    settings = None
    if len(game_row) > 10 and game_row[10]:
        settings = GameSettings(**json.loads(game_row[10]))
    else:
        settings = GameSettings()  # Default settings for old games

    current_round = game_row[11] if len(game_row) > 11 and game_row[11] else 1
    total_rounds = game_row[12] if len(game_row) > 12 and game_row[12] else 1

    game = GameSession(
        code=game_row[0],
        host_name=game_row[1],
        phase=GamePhase(game_row[2]),
        secret_word=game_row[3],
        impostor_name=game_row[4],
        helper_clue=game_row[5],
        turn_order=json.loads(game_row[6]) if game_row[6] else [],
        current_turn_index=game_row[7],
        players=players,
        clues=clues,
        votes=votes,
        created_at=datetime.fromisoformat(game_row[8]),
        settings=settings,
        current_round=current_round,
        total_rounds=total_rounds
    )

    return game


def delete_game(code: str):
    """Delete game from database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM games WHERE code = ?", (code,))
    conn.commit()
    conn.close()


def get_all_game_codes() -> list[str]:
    """Get all active game codes."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT code FROM games")
    codes = [row[0] for row in cursor.fetchall()]
    conn.close()
    return codes


# Initialize database on import
init_db()
