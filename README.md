# Flappy Break

A Flappy Bird-style game built with Python and Pygame. All graphics and
sounds are generated in code, with no image or audio files.

## Features
- Solo, 2-player and vs-AI modes (easy / medium / hard AI)
- Difficulty rises with your score
- Saved top-10 leaderboard
- Pause, mute and animated menus

## How to run
    pip install -r requirements.txt
    python main.py

## Controls
| Action | Key |
|---|---|
| Player 1 flap | Space or W |
| Player 2 flap | Up Arrow |
| Pause | P or Esc |
| Mute | M |
| Menus | Arrows + Enter, or mouse |

## Project structure
- `game.py` – main game loop, states and screens
- `bird.py`, `pipe.py` – game objects
- `ai.py` – AI pilot
- `player.py` – per-player score and controls
- `leaderboard.py` – saving and loading scores
- `ui.py`, `sound.py` – menus and generated sound effects
- `settings.py` – all tunable values

Made by Kajal Singh.