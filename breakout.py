"""
breakout.py
by Thomas Chung
on 2025-08-26

This script implements the classic Breakout arcade game using Pygame.

Features:
- 1024x768 game window with 680px game area and 88px status box
- 12 rows × 20 columns of colored bricks (240 total)
- Score system with different points per brick color (Red=7, Orange=5, Yellow=3, Green=1)
- 5 lives system with ball reset on life loss
- Manual start - game waits for player to begin
- Pause/resume functionality during gameplay
- Game over and victory states with restart option
- Interactive dependency installation with (Y/n) prompt for pygame

Controls:
- Arrow Keys: Move paddle left/right
- Space Bar: Start game (when ready) / Pause-unpause game (when playing)
- R: Restart game (when game over or victory)
- Q: Quit game at any time

Game mechanics:
1. Game starts in "ready" state - press Space Bar to begin
2. Ball bounces off walls, paddle, and bricks
3. Hitting bricks destroys them and adds points
4. Ball angle changes based on where it hits the paddle
5. Player loses a life when ball goes off bottom
6. Game ends when all lives lost or all bricks destroyed
7. Restart returns to ready state for new game

User interface:
- Top left: Remaining ball counter (5 of 5)
- Top right: Score display with room for large numbers
- Bottom: Status box with controls and current game state
- Clear status messages for ready, playing, paused, game over, and victory states
"""

import os
import sys
import math
import warnings

# Check for pygame dependency
try:
    os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
    warnings.filterwarnings("ignore", category=UserWarning, module="pygame.pkgdata")
    import pygame
except ImportError:
    print("Error: pygame is required to run this game.")
    install = input("Would you like to install pygame now? (Y/n): ").strip().lower()
    
    if install in ['y', 'yes', '']:
        import subprocess
        try:
            # Try pip first, then pip3 if pip fails
            try:
                print("Installing pygame...")
                subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame"])
            except subprocess.CalledProcessError:
                print("Trying with pip3...")
                subprocess.check_call([sys.executable, "-m", "pip3", "install", "pygame"])
            
            print("pygame installed successfully!")
            print("Please restart the game to play.")
            
            # Try importing pygame again after installation
            os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
            warnings.filterwarnings("ignore", category=UserWarning, module="pygame.pkgdata")
            import pygame
            
        except subprocess.CalledProcessError as e:
            print(f"Failed to install pygame automatically: {e}")
            print("Please install pygame manually by running:")
            print("  pip install pygame")
            print("or")
            print("  pip3 install pygame")
            sys.exit(1)
    else:
        print("pygame installation cancelled.")
        print("Please install pygame manually by running:")
        print("  pip install pygame")
        print("or")
        print("  pip3 install pygame")
        sys.exit(1)

pygame.init()

WIDTH = 1024
HEIGHT = 768
GAME_HEIGHT = 680  # Game area height, leaving space for status box
STATUS_BOX_HEIGHT = 88  # Height of status box at bottom
FPS = 60

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 100, 255)
RED = (255, 0, 0)
ORANGE = (255, 165, 0)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 0)

PADDLE_WIDTH = 80
PADDLE_HEIGHT = 10
PADDLE_SPEED = 8

BALL_SIZE = 8
BALL_SPEED = 3

BRICK_WIDTH = 40
BRICK_HEIGHT = 15
BRICK_ROWS = 12
BRICK_COLS = 20

class Paddle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.speed = PADDLE_SPEED
        self.rect = pygame.Rect(x, y, self.width, self.height)
    
    def update(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.width:
            self.x += self.speed
        self.rect.x = self.x
    
    def draw(self, screen):
        pygame.draw.rect(screen, BLUE, self.rect)

class Ball:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = BALL_SIZE
        self.speed_x = BALL_SPEED
        self.speed_y = -BALL_SPEED
        self.rect = pygame.Rect(x, y, self.size, self.size)
    
    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.rect.x = self.x
        self.rect.y = self.y
        
        if self.x <= 0 or self.x >= WIDTH - self.size:
            self.speed_x = -self.speed_x
        if self.y <= 0:
            self.speed_y = -self.speed_y
    
    def draw(self, screen):
        pygame.draw.rect(screen, WHITE, self.rect)
    
    def reset(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.speed_x = BALL_SPEED
        self.speed_y = -BALL_SPEED

class Brick:
    def __init__(self, x, y, color, points):
        self.x = x
        self.y = y
        self.width = BRICK_WIDTH
        self.height = BRICK_HEIGHT
        self.color = color
        self.points = points
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.destroyed = False
    
    def draw(self, screen):
        if not self.destroyed:
            pygame.draw.rect(screen, self.color, self.rect)
            pygame.draw.rect(screen, BLACK, self.rect, 1)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Breakout")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.score = 0
        self.lives = 5
        self.game_state = "ready"
        self.paused = False
        
        self.paddle = Paddle(WIDTH // 2 - PADDLE_WIDTH // 2, GAME_HEIGHT - 60)
        self.ball = Ball(WIDTH // 2, HEIGHT // 2)
        self.bricks = []
        
        self.create_bricks()
    
    def create_bricks(self):
        brick_colors = [
            (RED, 7), (RED, 7),
            (ORANGE, 5), (ORANGE, 5), 
            (YELLOW, 3), (YELLOW, 3),
            (GREEN, 1), (GREEN, 1),
            (GREEN, 1), (GREEN, 1),
            (GREEN, 1), (GREEN, 1)
        ]
        
        start_y = 60
        total_brick_width = BRICK_COLS * BRICK_WIDTH + (BRICK_COLS - 1) * 2
        start_x = (WIDTH - total_brick_width) // 2
        
        for row in range(BRICK_ROWS):
            color, points = brick_colors[row]
            for col in range(BRICK_COLS):
                x = col * (BRICK_WIDTH + 2) + start_x
                y = row * (BRICK_HEIGHT + 2) + start_y
                self.bricks.append(Brick(x, y, color, points))
    
    def handle_collisions(self):
        if self.ball.rect.colliderect(self.paddle.rect):
            self.ball.speed_y = -abs(self.ball.speed_y)
            
            paddle_center = self.paddle.x + self.paddle.width // 2
            ball_center = self.ball.x + self.ball.size // 2
            diff = ball_center - paddle_center
            self.ball.speed_x = diff * 0.1
        
        for brick in self.bricks:
            if not brick.destroyed and self.ball.rect.colliderect(brick.rect):
                brick.destroyed = True
                self.score += brick.points
                self.ball.speed_y = -self.ball.speed_y
                break
    
    def check_game_over(self):
        if self.ball.y > GAME_HEIGHT:
            self.lives -= 1
            if self.lives <= 0:
                self.game_state = "game_over"
            else:
                self.ball.reset()
        
        active_bricks = sum(1 for brick in self.bricks if not brick.destroyed)
        if active_bricks == 0:
            self.game_state = "victory"
    
    def draw_ui(self):
        # Top score and lives
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        lives_text = self.font.render(f"Remaining Ball: {self.lives} of 5", True, WHITE)
        self.screen.blit(lives_text, (10, 10))
        self.screen.blit(score_text, (WIDTH - 150, 10))
        
        # Status box at bottom
        status_box_y = GAME_HEIGHT
        pygame.draw.rect(self.screen, (40, 40, 40), (0, status_box_y, WIDTH, STATUS_BOX_HEIGHT))
        pygame.draw.line(self.screen, WHITE, (0, status_box_y), (WIDTH, status_box_y), 2)
        
        # Status box content
        small_font = pygame.font.Font(None, 24)
        medium_font = pygame.font.Font(None, 28)
        
        # Instructions - centered in status box
        controls_text = small_font.render("[Arrow Keys] Move Paddle  |  [SPACE BAR] Pause Game  |  [R] Restart Game  |  [Q] Quit Game", True, WHITE)
        controls_rect = controls_text.get_rect(center=(WIDTH//2, status_box_y + 25))
        self.screen.blit(controls_text, controls_rect)
        
        # Current status - centered in status box
        if self.game_state == "ready":
            status_text = medium_font.render("Press [SPACE BAR] to Start Game", True, GREEN)
        elif self.paused:
            status_text = medium_font.render("PAUSED - Press [SPACE BAR] to continue", True, YELLOW)
        elif self.game_state == "game_over":
            status_text = medium_font.render("GAME OVER - Press [R] to Restart", True, RED)
        elif self.game_state == "victory":
            status_text = medium_font.render("VICTORY! - Press [R] to Restart", True, GREEN)
        else:
            active_bricks = sum(1 for brick in self.bricks if not brick.destroyed)
            total_bricks = len(self.bricks)
            status_text = medium_font.render(f"Playing - Bricks remaining: {active_bricks} of {total_bricks}", True, WHITE)
        
        status_rect = status_text.get_rect(center=(WIDTH//2, status_box_y + 55))
        self.screen.blit(status_text, status_rect)
    
    def restart(self):
        self.score = 0
        self.lives = 5
        self.game_state = "ready"
        self.paused = False
        self.ball.reset()
        self.paddle = Paddle(WIDTH // 2 - PADDLE_WIDTH // 2, GAME_HEIGHT - 60)
        self.bricks = []
        self.create_bricks()
    
    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r and self.game_state in ["game_over", "victory"]:
                        self.restart()
                    elif event.key == pygame.K_SPACE:
                        if self.game_state == "ready":
                            self.game_state = "playing"
                        elif self.game_state == "playing":
                            self.paused = not self.paused
                    elif event.key == pygame.K_q:
                        running = False
            
            keys = pygame.key.get_pressed()
            
            if self.game_state == "playing" and not self.paused:
                self.paddle.update(keys)
                self.ball.update()
                self.handle_collisions()
                self.check_game_over()
            
            self.screen.fill(BLACK)
            
            self.paddle.draw(self.screen)
            self.ball.draw(self.screen)
            
            for brick in self.bricks:
                brick.draw(self.screen)
            
            self.draw_ui()
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()