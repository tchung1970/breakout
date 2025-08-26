# Breakout Game

A classic Breakout arcade game implementation using Python and Pygame.

## Features

- **Game Window**: 1024x768 with dedicated game area (680px) and status box (88px)
- **Brick Grid**: 12 rows × 20 columns of colored bricks (240 total)
- **Scoring System**: Different points per brick color (Red=7, Orange=5, Yellow=3, Green=1)
- **Lives System**: 5 lives with ball reset on life loss
- **Manual Start**: Game waits for player to begin - no automatic start
- **Pause/Resume**: Full pause functionality during gameplay
- **Game States**: Ready, playing, paused, game over, and victory states
- **Smart Installation**: Interactive pygame installation with (Y/n) prompt

## Controls

- **Arrow Keys**: Move paddle left/right
- **Space Bar**: Start game (when ready) / Pause-unpause game (when playing)
- **R**: Restart game (when game over or victory)
- **Q**: Quit game at any time

## Installation

1. Make sure you have Python installed on your system
2. Run the game - if pygame is missing, the game will automatically prompt you to install it:
   ```
   Error: pygame is required to run this game.
   Would you like to install pygame now? (Y/n):
   ```
   Type `Y` or press Enter to automatically install pygame, or `n` to cancel and install manually.

## How to Run

```bash
python breakout.py
```

## Game Mechanics

1. Game starts in "ready" state - press Space Bar to begin
2. Ball bounces off walls, paddle, and bricks
3. Hitting bricks destroys them and adds points to your score
4. Ball angle changes based on where it hits the paddle
5. Player loses a life when ball goes off the bottom
6. Game ends when all lives are lost or all bricks are destroyed
7. Restart returns to ready state for a new game

## User Interface

- **Top Left**: Remaining ball counter (e.g., "Remaining Ball: 5 of 5")
- **Top Right**: Score display with room for large numbers
- **Bottom**: Status box with controls and current game state
- **Status Messages**: Clear indicators for ready, playing, paused, game over, and victory states

## Author

**Thomas Chung**  
Created: August 26, 2025

## License

This project is open source and available under the MIT [LICENSE](LICENSE).