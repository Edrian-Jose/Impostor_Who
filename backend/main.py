"""FastAPI app for Impostor Who? - HTTP routes and WebSocket endpoint."""

import json
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import game as game_module
from models import GamePhase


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
        join_url=f"http://{server_ip}:8080/join/{game.code}"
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
    }

    # Add game state for reconnection
    if is_reconnecting and game.phase != GamePhase.LOBBY:
        connected_payload["secret_word"] = None if player.is_impostor else game.secret_word
        connected_payload["is_impostor"] = player.is_impostor
        connected_payload["turn_order"] = game.turn_order
        connected_payload["current_turn_index"] = game.current_turn_index
        connected_payload["clues"] = [{"player_name": c.player_name, "text": c.text} for c in game.clues]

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
            "current_turn_index": game.current_turn_index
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
        "current_player": game.turn_order[0] if game.turn_order else None
    })


async def handle_submit_clue(game_code: str, player_name: str, clue: str):
    """Handle clue submission."""
    success, error = game_module.submit_clue(game_code, player_name, clue)
    if not success:
        await send_error(game_code, player_name, "CLUE_FAILED", error)
        return

    game = game_module.get_game(game_code)
    next_player = game.get_current_turn_player()

    await broadcast(game_code, "clue_submitted", {
        "player_name": player_name,
        "clue": clue,
        "current_turn_index": game.current_turn_index,
        "current_player": next_player
    })

    # Check if voting phase started
    if game.phase == GamePhase.VOTING:
        await broadcast(game_code, "voting_started", {
            "phase": "voting",
            "clues": [{"player_name": c.player_name, "text": c.text} for c in game.clues],
            "voting_timeout_seconds": 60
        })


async def handle_cast_vote(game_code: str, player_name: str, target_name: str):
    """Handle vote casting."""
    success, error = game_module.cast_vote(game_code, player_name, target_name)
    if not success:
        await send_error(game_code, player_name, "VOTE_FAILED", error)
        return

    game = game_module.get_game(game_code)
    connected_count = game_module.get_connected_player_count(game_code)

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
    result = game_module.calculate_winner(game_code)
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
    print(f"Players can join at: http://{host_ip}:8080\n")
    uvicorn.run(app, host="0.0.0.0", port=8080)
