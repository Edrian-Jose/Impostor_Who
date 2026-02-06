"""FastAPI app for Impostor Who? - HTTP routes and WebSocket endpoint."""

import json
import asyncio
import time
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import game as game_module
from models import GamePhase, GameSettings, ClueTimer


app = FastAPI(title="Impostor Who?", version="1.0.0")

# Background cleanup task
cleanup_task = None

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for local network
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# HTTP Endpoints
# ============================================================================

class CreateGameRequest(BaseModel):
    host_name: str
    device_id: str


class CreateGameResponse(BaseModel):
    game_code: str
    host_name: str
    join_url: str


@app.post("/api/games", response_model=CreateGameResponse, status_code=201)
async def create_game(request: CreateGameRequest, req: Request):
    """Create a new game session."""
    host_ip = req.client.host if req.client else "unknown"
    server_ip = game_module.get_host_ip()

    game = game_module.create_game(request.host_name, host_ip, request.device_id)

    return CreateGameResponse(
        game_code=game.code,
        host_name=game.host_name,
        join_url=f"http://{server_ip}:3000/join/{game.code}"
    )


class GameInfoResponse(BaseModel):
    game_code: str
    player_count: int
    phase: str
    can_join: bool
    reason: str = ""


@app.get("/api/games/{code}", response_model=GameInfoResponse)
async def get_game_info(code: str):
    """Check if a game exists and can be joined."""
    game = game_module.get_game(code)

    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    can_join = game.phase == GamePhase.LOBBY and len(game.players) < 8
    reason = ""
    if not can_join:
        if game.phase != GamePhase.LOBBY:
            reason = "Game already in progress"
        else:
            reason = "Game is full"

    return GameInfoResponse(
        game_code=game.code,
        player_count=len(game.players),
        phase=game.phase.value,
        can_join=can_join,
        reason=reason
    )


# ============================================================================
# WebSocket Endpoint
# ============================================================================

@app.websocket("/ws/{game_code}/{player_name}")
async def websocket_endpoint(websocket: WebSocket, game_code: str, player_name: str, device_id: str = None):
    """WebSocket endpoint for real-time game communication."""
    game_code = game_code.upper()
    game = game_module.get_game(game_code)

    # Validate connection
    if not game:
        await websocket.close(code=4004, reason="Game not found")
        return

    # Check for reconnection or new join
    can_join, error, existing_player = game_module.can_join_game(game_code, player_name, device_id)
    is_reconnecting = existing_player is not None

    if not can_join:
        await websocket.close(code=4000, reason=error)
        return

    if is_reconnecting:
        # Reconnecting existing player
        game_module.rejoin_player(game_code, device_id)
        is_host = existing_player.is_host
    else:
        # New player joining
        client_ip = websocket.client.host if websocket.client else "unknown"
        existing_player = game_module.add_player(game_code, player_name, client_ip, device_id)
        is_host = existing_player.is_host if existing_player else False

    # Accept connection
    await websocket.accept()

    # Store connection
    if game_code not in game_module.connections:
        game_module.connections[game_code] = {}
    game_module.connections[game_code][player_name] = websocket

    # Mark player as connected
    game_module.set_player_connected(game_code, player_name, True)

    # Send connected message with full game state
    game = game_module.get_game(game_code)
    player = game.get_player(player_name)

    connected_payload = {
        "game_code": game_code,
        "player_name": player_name,
        "is_host": is_host,
        "is_reconnecting": is_reconnecting,
        "players": [{"name": p.name, "is_host": p.is_host, "is_connected": p.is_connected} for p in game.players],
        "phase": game.phase.value,
        # T018: Include settings in game_state sync for reconnection support
        "settings": {
            "category": game.settings.category if game.settings else "Food",
            "customWords": game.settings.custom_words if game.settings else None,
            "clueRounds": game.settings.clue_rounds if game.settings else 1,
            "clueTimer": game.settings.clue_timer if game.settings else "Off",
            "voteTimer": game.settings.vote_timer if game.settings else "60s",
            "scoringEnabled": game.settings.scoring_enabled if game.settings else False
        }
    }

    # Add game state for reconnection
    if is_reconnecting and game.phase != GamePhase.LOBBY:
        connected_payload["secret_word"] = None if player.is_impostor else game.secret_word
        connected_payload["is_impostor"] = player.is_impostor
        connected_payload["turn_order"] = game.turn_order
        connected_payload["current_turn_index"] = game.current_turn_index
        connected_payload["current_round"] = game.current_round
        connected_payload["total_rounds"] = game.total_rounds
        # T093: Include round_number with clues (Feature: 002-game-enhancements, US4)
        connected_payload["clues"] = [{"player_name": c.player_name, "text": c.text, "round_number": c.round_number} for c in game.clues]

        # T071: Add timer state for reconnection (Feature: 002-game-enhancements, US2)
        if game.clue_timer:
            connected_payload["timer"] = {
                "duration": game.clue_timer.duration,
                "remaining": game.clue_timer.get_remaining_time(),
                "currentPlayer": game.clue_timer.current_player_name
            }

        # Add helper clue if impostor and it's still potentially first turn
        if player.is_impostor and game.helper_clue and game.current_turn_index == 0:
            connected_payload["helper_clue"] = game.helper_clue

        if game.phase == GamePhase.VOTING:
            connected_payload["has_voted"] = player_name in game.votes
        elif game.phase == GamePhase.REVEAL:
            result = game_module.calculate_winner(game_code)
            connected_payload["result"] = result

    await send_message(websocket, "connected", connected_payload)

    # Broadcast player joined/reconnected to ALL players (including themselves for sync)
    if is_reconnecting:
        player = game.get_player(player_name)
        await broadcast(game_code, "player_reconnected", {
            "player": {"name": player.name, "is_host": player.is_host, "is_connected": player.is_connected},
            "player_name": player_name,
            "player_count": len([p for p in game.players if p.is_connected])
        })
    elif not is_host:
        await broadcast_to_others(game_code, player_name, "player_joined", {
            "player": {"name": player.name, "is_host": player.is_host, "is_connected": player.is_connected},
            "player_count": len(game.players)
        })

    try:
        # Message handling loop
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            msg_type = message.get("type")
            payload = message.get("payload", {})

            await handle_message(game_code, player_name, msg_type, payload)

    except WebSocketDisconnect:
        await handle_disconnect(game_code, player_name)
    except Exception as e:
        print(f"WebSocket error: {e}")
        await handle_disconnect(game_code, player_name)


async def handle_message(game_code: str, player_name: str, msg_type: str, payload: dict):
    """Handle incoming WebSocket messages."""
    game = game_module.get_game(game_code)
    if not game:
        return

    if msg_type == "start_game":
        await handle_start_game(game_code, player_name)

    elif msg_type == "submit_clue":
        await handle_submit_clue(game_code, player_name, payload.get("clue", ""))

    elif msg_type == "cast_vote":
        await handle_cast_vote(game_code, player_name, payload.get("target_name", ""))

    elif msg_type == "end_voting":
        await handle_end_voting(game_code, player_name)

    elif msg_type == "play_again":
        await handle_play_again(game_code, player_name)

    elif msg_type == "update_settings":
        await handle_update_settings(game_code, player_name, payload.get("settings", {}))


async def handle_start_game(game_code: str, player_name: str):
    """Handle start game message."""
    game = game_module.get_game(game_code)
    player = game.get_player(player_name)

    if not player or not player.is_host:
        await send_error(game_code, player_name, "NOT_HOST", "Only host can start game")
        return

    success, error = game_module.start_game(game_code)
    if not success:
        await send_error(game_code, player_name, "START_FAILED", error)
        return

    # Broadcast personalized game_started to each player
    game = game_module.get_game(game_code)
    for p in game.players:
        payload = {
            "phase": "playing",
            "secret_word": None if p.is_impostor else game.secret_word,
            "is_impostor": p.is_impostor,
            "turn_order": game.turn_order,
            "current_turn_index": game.current_turn_index,
            # Feature: 002-game-enhancements, US1 - Include round info
            "current_round": game.current_round,
            "total_rounds": game.total_rounds
        }

        # Add helper clue if impostor is first
        if p.is_impostor and game.helper_clue:
            payload["helper_clue"] = game.helper_clue

        await send_to_player(game_code, p.name, "game_started", payload)

    # After a brief moment, transition to clues phase
    game.phase = GamePhase.CLUES
    await broadcast(game_code, "clues_phase_started", {
        "phase": "clues",
        "current_turn_index": 0,
        "current_player": game.turn_order[0] if game.turn_order else None,
        "current_round": game.current_round,
        "total_rounds": game.total_rounds
    })

    # Start timer for first player's turn (T045-T047)
    # Add small delay to ensure clients are ready
    await asyncio.sleep(0.5)
    if game.turn_order and game.phase == GamePhase.CLUES:
        print(f"[DEBUG] Starting timer for first player: {game.turn_order[0]}")
        await start_clue_timer_for_player(game_code, game.turn_order[0])


async def handle_submit_clue(game_code: str, player_name: str, clue: str):
    """Handle clue submission."""
    game = game_module.get_game(game_code)
    old_round = game.current_round

    # T050: Stop timer if active for this player
    timer_was_active = (game.clue_timer and game.clue_timer.current_player_name == player_name)

    success, error = game_module.submit_clue(game_code, player_name, clue)
    if not success:
        await send_error(game_code, player_name, "CLUE_FAILED", error)
        return

    # T050, T051: Clear timer and broadcast timer_stopped
    if timer_was_active:
        game = game_module.get_game(game_code)
        game.clue_timer = None
        await broadcast(game_code, "timer_stopped", {
            "playerId": player_name,
            "playerName": player_name,
            "clue": clue
        })

    game = game_module.get_game(game_code)
    next_player = game.get_current_turn_player()

    await broadcast(game_code, "clue_submitted", {
        "player_name": player_name,
        "clue": clue,
        "current_turn_index": game.current_turn_index,
        "current_player": next_player,
        "current_round": game.current_round,
        "total_rounds": game.total_rounds
    })

    # Check if new round started (Feature: 002-game-enhancements, US1)
    if game.current_round > old_round:
        await broadcast(game_code, "round_started", {
            "current_round": game.current_round,
            "total_rounds": game.total_rounds,
            "current_turn_index": 0,
            "current_player": game.turn_order[0] if game.turn_order else None
        })
        # Start timer for first player of new round
        if game.turn_order and game.phase == GamePhase.CLUES:
            print(f"[DEBUG] New round {game.current_round} - starting timer for {game.turn_order[0]}")
            await start_clue_timer_for_player(game_code, game.turn_order[0])
    elif next_player and game.phase == GamePhase.CLUES:
        # Not a new round, just next player - start timer for next player
        print(f"[DEBUG] Next turn - starting timer for {next_player}")
        await start_clue_timer_for_player(game_code, next_player)

    # Check if voting phase started
    if game.phase == GamePhase.VOTING:
        # T093: Include round_number with clues for voting phase (Feature: 002-game-enhancements, US4)
        await broadcast(game_code, "voting_started", {
            "phase": "voting",
            "clues": [{"player_name": c.player_name, "text": c.text, "round_number": c.round_number} for c in game.clues],
            "voting_timeout_seconds": 60,
            "total_rounds": game.total_rounds
        })

        # T077: Start vote timer if vote_timer is not "Unlimited" (Feature: 002-game-enhancements, US3)
        if game.settings and game.settings.vote_timer != "Unlimited":
            vote_duration = int(game.settings.vote_timer.replace("s", ""))
            await broadcast(game_code, "vote_timer_start", {
                "duration": vote_duration
            })
            # Note: Vote timer doesn't auto-end voting, just shows countdown
            # Host can still manually end voting


async def timer_tick_loop(game_code: str):
    """
    T043, T047, T048: Background task to send timer tick events every 1 second.

    Runs while game.clue_timer exists. Broadcasts timer_tick events with remaining time.
    Auto-stops when timer expires or is cancelled.
    """
    try:
        while True:
            game = game_module.get_game(game_code)
            if not game or not game.clue_timer:
                break

            remaining = game.clue_timer.get_remaining_time()

            # T048: Broadcast timer_tick event
            await broadcast(game_code, "timer_tick", {
                "remaining": remaining
            })

            if remaining <= 0:
                # Timer expired
                await handle_timer_expiration(game_code)
                break

            await asyncio.sleep(1)
    except Exception as e:
        print(f"[ERROR] Timer tick loop error for game {game_code}: {e}")


async def start_clue_timer_for_player(game_code: str, player_name: str):
    """
    T045, T046, T047: Create and start timer for player's turn (if enabled in settings).

    Creates ClueTimer, broadcasts timer_start event, launches timer_tick_loop.
    """
    game = game_module.get_game(game_code)
    if not game or not game.settings:
        print(f"[DEBUG] Cannot start timer - game or settings not found")
        return

    # Only create timer in CLUES phase
    if game.phase != GamePhase.CLUES:
        print(f"[DEBUG] Cannot start timer - not in CLUES phase (current: {game.phase})")
        return

    # Only create timer if clue_timer setting is not "Off"
    if game.settings.clue_timer == "Off":
        print(f"[DEBUG] Timer disabled (setting is 'Off')")
        return

    # Parse duration from setting (e.g., "15s" -> 15)
    try:
        duration = int(game.settings.clue_timer.replace("s", ""))
    except:
        print(f"[ERROR] Invalid clue_timer value: {game.settings.clue_timer}")
        return

    # T045: Create ClueTimer
    game.clue_timer = ClueTimer(
        duration=duration,
        started_at=time.time(),
        current_player_name=player_name
    )

    print(f"[DEBUG] Timer started for {player_name}: {duration}s")

    # T046: Broadcast timer_start event
    await broadcast(game_code, "timer_start", {
        "duration": duration,
        "currentPlayerId": player_name,
        "currentPlayerName": player_name
    })

    # T047: Launch timer_tick_loop background task
    asyncio.create_task(timer_tick_loop(game_code))


async def handle_timer_expiration(game_code: str):
    """
    T044, T049: Handle timer expiration - auto-skip player with "..." clue.

    Called when timer reaches 0. Records "..." as clue and advances to next player.
    """
    game = game_module.get_game(game_code)
    if not game or not game.clue_timer:
        return

    player_name = game.clue_timer.current_player_name
    print(f"[DEBUG] Timer expired for {player_name} in game {game_code}")

    # Auto-skip: submit "..." as clue
    success, error = game_module.submit_clue(game_code, player_name, "...")
    if not success:
        print(f"[ERROR] Failed to auto-submit clue for {player_name}: {error}")

    # Clear timer
    game.clue_timer = None

    # Get next player
    game = game_module.get_game(game_code)
    next_player = game.get_current_turn_player()

    # T049: Broadcast timer_expired event
    await broadcast(game_code, "timer_expired", {
        "playerId": player_name,
        "playerName": player_name,
        "nextPlayerId": next_player,
        "nextPlayerName": next_player,
        "current_round": game.current_round,
        "total_rounds": game.total_rounds
    })

    # Broadcast the auto-submitted "..." clue
    await broadcast(game_code, "clue_submitted", {
        "player_name": player_name,
        "clue": "...",
        "current_turn_index": game.current_turn_index,
        "current_player": next_player,
        "current_round": game.current_round,
        "total_rounds": game.total_rounds,
        "auto_skipped": True
    })

    # Check if voting started after auto-skip
    if game.phase == GamePhase.VOTING:
        await broadcast(game_code, "voting_started", {
            "phase": "voting",
            "clues": [{"player_name": c.player_name, "text": c.text} for c in game.clues],
            "voting_timeout_seconds": 60
        })
    elif next_player and game.phase == GamePhase.CLUES:
        # Still in clues phase - start timer for next player
        await start_clue_timer_for_player(game_code, next_player)


async def handle_cast_vote(game_code: str, player_name: str, target_name: str):
    """Handle vote casting."""
    success, error = game_module.cast_vote(game_code, player_name, target_name)
    if not success:
        await send_error(game_code, player_name, "VOTE_FAILED", error)
        return

    game = game_module.get_game(game_code)
    connected_count = game_module.get_connected_player_count(game_code)

    # T073, T074: Broadcast vote progress with who has voted (Feature: 002-game-enhancements, US3)
    voters = list(game.votes.keys())  # Who has voted (not who they voted for)
    await broadcast(game_code, "vote_progress", {
        "votedCount": len(game.votes),
        "totalCount": connected_count,
        "voters": voters  # List of player names who have voted
    })

    # Keep old event for backward compatibility
    await broadcast(game_code, "vote_received", {
        "votes_cast": len(game.votes),
        "votes_needed": connected_count
    })

    # Check if reveal phase started
    if game.phase == GamePhase.REVEAL:
        await broadcast_reveal(game_code)


async def handle_end_voting(game_code: str, player_name: str):
    """Handle force end voting."""
    success, error = game_module.end_voting(game_code, player_name)
    if not success:
        await send_error(game_code, player_name, "END_VOTING_FAILED", error)
        return

    await broadcast_reveal(game_code)


async def broadcast_reveal(game_code: str):
    """Broadcast game reveal results."""
    game = game_module.get_game(game_code)
    result = game_module.calculate_winner(game_code)

    # T075, T076: Calculate and broadcast detailed vote results (Feature: 002-game-enhancements, US3)
    vote_counts = {}
    for player in game.players:
        vote_counts[player.name] = 0

    for target in game.votes.values():
        if target in vote_counts:
            vote_counts[target] += 1

    # Find eliminated player (most votes, ties favor impostor survival)
    max_votes = max(vote_counts.values()) if vote_counts else 0
    players_with_max = [name for name, count in vote_counts.items() if count == max_votes]

    eliminated_player = None
    if len(players_with_max) == 1:
        eliminated_player = players_with_max[0]
    # If tie, impostor survives (no elimination)

    # T076: Broadcast vote_reveal with detailed results
    await broadcast(game_code, "vote_reveal", {
        "voteResults": vote_counts,
        "impostorName": game.impostor_name,
        "eliminatedPlayer": eliminated_player
    })

    # Original reveal broadcast
    await broadcast(game_code, "game_revealed", {
        "phase": "reveal",
        **result
    })


async def handle_play_again(game_code: str, player_name: str):
    """Handle play again message."""
    success, error = game_module.play_again(game_code, player_name)
    if not success:
        await send_error(game_code, player_name, "PLAY_AGAIN_FAILED", error)
        return

    game = game_module.get_game(game_code)
    await broadcast(game_code, "game_reset", {
        "phase": "lobby",
        "players": [{"name": p.name, "is_host": p.is_host, "is_connected": p.is_connected} for p in game.players]
    })


async def handle_update_settings(game_code: str, player_name: str, settings_data: dict):
    """
    Handle update settings message (Feature: 002-game-enhancements, US1).

    Tasks: T013-T018
    - T013: Process settings updates from host
    - T014: Validate host-only
    - T015: Validate enums (category, clue_timer, vote_timer)
    - T016: Validate custom words (min 10 if category=="Custom")
    - T017: Broadcast settings_updated to all players
    - T018: Settings included in game_state sync (handled in connected payload)
    """
    print(f"\n[DEBUG] ========== UPDATE SETTINGS REQUEST ==========")
    print(f"[DEBUG] Game Code: {game_code}")
    print(f"[DEBUG] Player: {player_name}")
    print(f"[DEBUG] Settings Data Received: {settings_data}")

    game = game_module.get_game(game_code)
    if not game:
        print(f"[DEBUG] ERROR: Game not found!")
        return

    player = game.get_player(player_name)

    # T014: Host-only validation
    if not player or not player.is_host:
        await send_error(game_code, player_name, "UNAUTHORIZED", "Only the host can update game settings")
        return

    # T037: Prevent settings changes during active game
    if game.phase != GamePhase.LOBBY:
        await send_error(game_code, player_name, "GAME_NOT_IN_LOBBY", "Cannot change settings during an active game")
        return

    # T015: Validate enum values
    valid_categories = ["Food", "Animals", "Movies", "Objects", "Sports", "Custom"]
    valid_clue_timers = ["Off", "10s", "15s", "30s"]
    valid_vote_timers = ["30s", "60s", "90s", "Unlimited"]

    category = settings_data.get("category", "Food")
    clue_timer = settings_data.get("clueTimer", "Off")
    vote_timer = settings_data.get("voteTimer", "60s")

    if category not in valid_categories:
        await send_error(game_code, player_name, "INVALID_SETTINGS", f"Invalid category: '{category}'. Must be one of: {', '.join(valid_categories)}")
        return

    if clue_timer not in valid_clue_timers:
        await send_error(game_code, player_name, "INVALID_SETTINGS", f"Invalid clue timer: '{clue_timer}'. Must be one of: {', '.join(valid_clue_timers)}")
        return

    if vote_timer not in valid_vote_timers:
        await send_error(game_code, player_name, "INVALID_SETTINGS", f"Invalid vote timer: '{vote_timer}'. Must be one of: {', '.join(valid_vote_timers)}")
        return

    # T016: Validate custom words if category is Custom
    custom_words = settings_data.get("customWords")
    if category == "Custom":
        if not custom_words or not isinstance(custom_words, list) or len(custom_words) < 10:
            await send_error(game_code, player_name, "INVALID_SETTINGS", "Custom word list must contain at least 10 words")
            return

    # Update game settings
    game.settings = GameSettings(
        category=category,
        custom_words=custom_words if category == "Custom" else None,
        clue_rounds=settings_data.get("clueRounds", 1),
        clue_timer=clue_timer,
        vote_timer=vote_timer,
        scoring_enabled=settings_data.get("scoringEnabled", False)
    )

    # Sync total_rounds with settings.clue_rounds
    game.total_rounds = game.settings.clue_rounds

    print(f"[DEBUG] Settings updated for game {game_code}:")
    print(f"  Category: {game.settings.category}")
    print(f"  Clue Rounds: {game.settings.clue_rounds}")
    print(f"  Total Rounds: {game.total_rounds}")
    print(f"  Clue Timer: {game.settings.clue_timer}")
    print(f"  Scoring: {game.settings.scoring_enabled}")

    # Persist to database
    import database as db
    db.save_game(game)
    print(f"[DEBUG] Settings saved to database")

    # T017: Broadcast settings_updated to all players
    await broadcast(game_code, "settings_updated", {
        "settings": {
            "category": game.settings.category,
            "customWords": game.settings.custom_words,
            "clueRounds": game.settings.clue_rounds,
            "clueTimer": game.settings.clue_timer,
            "voteTimer": game.settings.vote_timer,
            "scoringEnabled": game.settings.scoring_enabled
        },
        "updatedBy": player_name,
        "updatedByName": player_name
    })


async def handle_disconnect(game_code: str, player_name: str):
    """Handle player disconnect."""
    game = game_module.get_game(game_code)
    if not game:
        return

    player = game.get_player(player_name)
    if not player:
        return

    # Remove from connections
    if game_code in game_module.connections and player_name in game_module.connections[game_code]:
        del game_module.connections[game_code][player_name]

    # Mark as disconnected
    game_module.set_player_connected(game_code, player_name, False)

    # Broadcast player disconnection
    await broadcast(game_code, "player_left", {
        "player_name": player_name,
        "is_host": player.is_host,
        "player_count": len([p for p in game.players if p.is_connected])
    })

    # Note: Host disconnection is now handled by timeout (30s to rejoin)
    # The background cleanup task will end the game if host doesn't return

    # If in clue phase and it was their turn, don't immediately skip
    # The background task will handle it after 30s timeout


# ============================================================================
# WebSocket Helper Functions
# ============================================================================

async def send_message(websocket: WebSocket, msg_type: str, payload: dict):
    """Send a message to a specific WebSocket."""
    await websocket.send_json({"type": msg_type, "payload": payload})


async def send_to_player(game_code: str, player_name: str, msg_type: str, payload: dict):
    """Send a message to a specific player."""
    if game_code in game_module.connections and player_name in game_module.connections[game_code]:
        ws = game_module.connections[game_code][player_name]
        try:
            await ws.send_json({"type": msg_type, "payload": payload})
        except Exception:
            pass


async def send_error(game_code: str, player_name: str, code: str, message: str):
    """Send an error message to a specific player."""
    await send_to_player(game_code, player_name, "error", {
        "code": code,
        "message": message
    })


async def broadcast(game_code: str, msg_type: str, payload: dict):
    """Broadcast a message to all connected players in a game."""
    if game_code not in game_module.connections:
        return

    message = {"type": msg_type, "payload": payload}
    for ws in game_module.connections[game_code].values():
        try:
            await ws.send_json(message)
        except Exception:
            pass


async def broadcast_to_others(game_code: str, exclude_player: str, msg_type: str, payload: dict):
    """Broadcast a message to all players except one."""
    if game_code not in game_module.connections:
        return

    message = {"type": msg_type, "payload": payload}
    for player_name, ws in game_module.connections[game_code].items():
        if player_name != exclude_player:
            try:
                await ws.send_json(message)
            except Exception:
                pass


# ============================================================================
# Background Tasks
# ============================================================================

async def cleanup_disconnected_players():
    """Background task to clean up disconnected players and handle timeouts."""
    global cleanup_task

    while True:
        try:
            await asyncio.sleep(5)  # Check every 5 seconds

            # Get all active games
            for game_code in list(game_module.games.keys()):
                game = game_module.get_game(game_code)
                if not game:
                    continue

                # Check for turn skip (disconnected player's turn > 30s)
                if game.phase == GamePhase.CLUES:
                    if game_module.should_skip_current_turn(game_code):
                        success, next_player = game_module.skip_disconnected_turn(game_code)
                        if success:
                            game = game_module.get_game(game_code)
                            await broadcast(game_code, "clue_submitted", {
                                "player_name": game.turn_order[game.current_turn_index - 1],
                                "clue": "(disconnected - skipped)",
                                "current_turn_index": game.current_turn_index,
                                "current_player": next_player
                            })

                            # Check if voting started
                            if game.phase == GamePhase.VOTING:
                                await broadcast(game_code, "voting_started", {
                                    "phase": "voting",
                                    "clues": [{"player_name": c.player_name, "text": c.text} for c in game.clues],
                                    "voting_timeout_seconds": 60
                                })

                # Check for timed-out players (disconnected > 30s)
                timed_out = game_module.check_disconnection_timeouts(game_code)
                if timed_out:
                    # Check if host is among timed out
                    host_timed_out = any(player_name == game.host_name for player_name in timed_out)

                    if host_timed_out:
                        # Host timed out - end game immediately
                        await broadcast(game_code, "game_ended", {
                            "reason": "host_disconnected"
                        })
                        game_module.delete_game(game_code)
                    else:
                        # Remove non-host timed-out players
                        should_end = game_module.remove_timed_out_players(game_code, timed_out)

                        # Broadcast removal
                        for player_name in timed_out:
                            await broadcast(game_code, "player_removed", {
                                "player_name": player_name,
                                "reason": "disconnected_timeout"
                            })

                        # Reload game and check player count
                        game = game_module.get_game(game_code)
                        if game and should_end:
                            await broadcast(game_code, "game_ended", {
                                "reason": "not_enough_players"
                            })
                            game_module.delete_game(game_code)

        except Exception as e:
            print(f"Cleanup task error: {e}")


@app.on_event("startup")
async def startup_event():
    """Start background tasks on server startup."""
    import database as db

    # Initialize database schema (creates tables if they don't exist)
    db.init_db()

    # T012: Run database migration for game enhancements (Feature: 002)
    db.migrate_database()

    global cleanup_task
    cleanup_task = asyncio.create_task(cleanup_disconnected_players())


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up background tasks on server shutdown."""
    global cleanup_task
    if cleanup_task:
        cleanup_task.cancel()


# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    host_ip = game_module.get_host_ip()
    print(f"\nImpostor Who? Server starting...")
    print(f"Local IP: {host_ip}")
    print(f"Players can join at: http://{host_ip}:3000\n")
    uvicorn.run(app, host="0.0.0.0", port=3000)
