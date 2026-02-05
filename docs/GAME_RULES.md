# Impostor Who? - Game Rules

## Overview

A social deduction party game where players give clues about a secret word. One player (the impostor) doesn't know the word and must blend in.

## Win Conditions

- **Non-Impostors Win**: If they vote out the impostor (majority vote)
- **Impostor Wins**: If they avoid detection (tie votes favor impostor)

## Game Flow

1. **Lobby** - Host creates game, players join with 4-letter code
2. **Word Reveal** - Everyone sees the word EXCEPT the impostor
3. **Clue Round** - Players give clues in random order
4. **Voting** - Vote for who you think is the impostor
5. **Reveal** - See results, play again

## Clue Rules

### What You CAN Do
- Give any clue that helps others identify the word
- Use single words or phrases (multi-word allowed)
- **Impostor**: Can even use the secret word itself (risky!)

### What You CANNOT Do

#### 1. Use the Secret Word (Non-Impostors Only)
- ❌ If word is "pizza", you cannot say "pizza" or "pizzas"
- ❌ Cannot use words containing the secret word: "pizza" blocks "pizzeria"
- ✅ Impostor CAN say the word (obvious tell they're the impostor!)

#### 2. Repeat Previous Clues
- ❌ Cannot use exact same clue another player used
- ❌ Cannot use words from previous clues
- ❌ Cannot use parts of previous clues

**Examples**:
- If someone said "moonlight", you cannot say "moon", "light", or "moonlight"
- If someone said "fast food", you cannot say "food", "fast", or "fast food"
- If someone said "italian", you cannot say "italy" or "italian"

#### 3. Use Helper Clue (First-Turn Impostor Only)
- If you're the impostor and go first, you get a helper clue
- ❌ You cannot submit the helper clue itself
- ❌ You cannot submit words that overlap with the helper

**Example**:
- Helper clue: "italian"
- ❌ Cannot say "italian"
- ❌ Cannot say "italy"
- ✅ CAN say "cheese", "round", "food", etc.

## First-Turn Impostor Advantage

If the impostor is randomly selected to go first:
- They receive a **helper clue** related to the secret word
- Helper clue is shown ONLY to them, ONLY on their turn
- Helps them give a believable clue without knowing the word

**Example**:
- Secret word: "pizza"
- Impostor goes first, gets helper: "italian"
- Impostor can give clue like "cheese" or "food" using context from "italian"

## Player Count Rules

- **Minimum**: 3 players to start
- **Maximum**: 8 players per game
- **Disconnection**: If players disconnect and < 3 remain, game ends

## Disconnection & Reconnection

### Temporary Disconnect (< 30 seconds)
- Player marked as "offline" (grayed out)
- Slot preserved
- Their turn is waited for
- Can rejoin anytime

### Timeout (> 30 seconds)
- Turn automatically skipped (if it's their turn)
- Player permanently removed
- Game ends if < 3 players remain

### Host Disconnect
- Host has 30 seconds to rejoin
- Players see warning message
- If host doesn't return: game ends for everyone

### Reconnection
- Close browser and reopen → see "Rejoin Game?" dialog
- Click "Rejoin" → full state restored (word, impostor status, clues, votes)
- Works even mid-game or mid-turn

## Voting Rules

- **Cannot vote for yourself**
- **Votes hidden** until all cast or host force-ends (60s timer)
- **Ties favor impostor** - if votes are tied, impostor wins
- **Majority wins** - most votes determines elimination

## Special Cases

- **Empty clue**: Submit button disabled until text entered
- **Multi-word clues**: Fully allowed
- **All players disconnected**: Game automatically deleted after timeout
- **Play again**: Host can reset to lobby with same players
