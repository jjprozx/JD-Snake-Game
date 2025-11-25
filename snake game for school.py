import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 600, 600
GRID_SIZE = 20
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE
FPS = 10

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

class Snake:
    def __init__(self):
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = (1, 0)
        self.length = 1
    
    def get_head_position(self):
        return self.positions[0]
    
    def update(self):
        head = self.get_head_position()
        x, y = self.direction
        new_x = (head[0] + x) % GRID_WIDTH
        new_y = (head[1] + y) % GRID_HEIGHT
        new_head = (new_x, new_y)
        
        # Check collision with self
        if new_head in self.positions[1:]:
            return False
        
        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.positions.pop()
        return True
    
    def grow(self):
        self.length += 1
    
    def change_direction(self, direction):
        # Prevent 180-degree turns
        if (direction[0] * -1, direction[1] * -1) != self.direction:
            self.direction = direction
    
    def draw(self, surface):
        for i, p in enumerate(self.positions):
            color = GREEN if i == 0 else BLUE  # Head is green, body is blue
            rect = pygame.Rect((p[0] * GRID_SIZE, p[1] * GRID_SIZE), (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)

class Food:
    def __init__(self):
        self.positions = []
        self.generate_food(3)  # Start with 3 foods
    
    def generate_food(self, count=1):
        for _ in range(count):
            while True:
                position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
                if position not in self.positions:
                    self.positions.append(position)
                    break
    
    def draw(self, surface):
        colors = [RED, YELLOW, (255, 165, 0)]  # Different colors for foods
        for i, pos in enumerate(self.positions):
            color = colors[i % len(colors)]
            rect = pygame.Rect((pos[0] * GRID_SIZE, pos[1] * GRID_SIZE), (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Snake Game - Python Edition")
        self.clock = pygame.time.Clock()
        self.snake = Snake()
        self.food = Food()
        self.font = pygame.font.SysFont('arial', 20)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.snake.change_direction((0, -1))
                elif event.key == pygame.K_DOWN:
                    self.snake.change_direction((0, 1))
                elif event.key == pygame.K_LEFT:
                    self.snake.change_direction((-1, 0))
                elif event.key == pygame.K_RIGHT:
                    self.snake.change_direction((1, 0))
    
    def update(self):
        # Update snake position
        if not self.snake.update():
            return False  # Game over
        
        # Check if snake ate any food
        head = self.snake.get_head_position()
        for i, food_pos in enumerate(self.food.positions):
            if head == food_pos:
                # Remove eaten food and generate new one
                self.food.positions.pop(i)
                self.food.generate_food(1)
                # Grow snake
                self.snake.grow()
                break
        
        return True
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw grid (optional)
        for x in range(0, WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, (40, 40, 40), (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, (40, 40, 40), (0, y), (WIDTH, y))
        
        # Draw snake and food
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        
        # Draw length info
        length_text = self.font.render(f"Length: {self.snake.length}", True, WHITE)
        self.screen.blit(length_text, (10, 10))
        
        pygame.display.flip()
    
    def run(self):
        while True:
            self.handle_events()
            
            if not self.update():
                # Game over
                game_over_text = self.font.render("Game Over! Press any key to exit", True, WHITE)
                self.screen.blit(game_over_text, (WIDTH//2 - 150, HEIGHT//2))
                pygame.display.flip()
                
                # Wait for key press to exit
                waiting = True
                while waiting:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT or event.type == pygame.KEYDOWN:
                            waiting = False
                            pygame.quit()
                            sys.exit()
                    self.clock.tick(FPS)
                break
            
            self.draw()
            self.clock.tick(FPS)

if __name__ == "__main__":
    game = Game()
    game.run()