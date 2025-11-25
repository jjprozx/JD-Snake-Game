import pygame
import random
import sys

# شروع کار با pygame
pygame.init()

# ابعاد صفحه بازی
WIDTH, HEIGHT = 600, 600
GRID_SIZE = 20
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE

# سرعت‌های مختلف بر اساس درجه سختی
DIFFICULTY_SPEEDS = {
    "Easy": 8,      # کندتر
    "Normal": 10,   # معمولی (همان سرعت فعلی)
    "Hard": 15      # سریع‌تر
}

# رنگ‌های مورد استفاده (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GRAY = (100, 100, 100)
LIGHT_BLUE = (100, 100, 255)
DARK_BLUE = (0, 0, 150)

# ---------------------------
# کلاس مار (Snake)
# ---------------------------
class Snake:
    def __init__(self):
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = (1, 0)
        self.length = 1
        self.has_moved = False

    def get_head_position(self):
        return self.positions[0]

    def update(self):
        if not self.has_moved:
            return True
            
        head = self.get_head_position()
        x, y = self.direction
        new_x = head[0] + x
        new_y = head[1] + y
        new_head = (new_x, new_y)

        if new_x < 0 or new_x >= GRID_WIDTH or new_y < 0 or new_y >= GRID_HEIGHT:
            return False

        if new_head in self.positions[1:]:
            return False

        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.positions.pop()
        return True

    def grow(self):
        self.length += 1

    def change_direction(self, direction):
        if (direction[0] * -1, direction[1] * -1) != self.direction:
            self.direction = direction
            self.has_moved = True

    def draw(self, surface):
        for i, p in enumerate(self.positions):
            color = GREEN if i == 0 else BLUE
            rect = pygame.Rect((p[0] * GRID_SIZE, p[1] * GRID_SIZE), (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)

# ---------------------------
# کلاس غذا (Food)
# ---------------------------
class Food:
    def __init__(self):
        self.positions = []
        self.generate_food(3)

    def generate_food(self, count=1):
        for _ in range(count):
            while True:
                position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
                if position not in self.positions:
                    self.positions.append(position)
                    break

    def draw(self, surface):
        for pos in self.positions:
            rect = pygame.Rect((pos[0] * GRID_SIZE, pos[1] * GRID_SIZE), (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, RED, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)

# ---------------------------
# کلاس دکمه برای منو
# ---------------------------
class Button:
    def __init__(self, x, y, width, height, text, color=LIGHT_BLUE, hover_color=BLUE, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.current_color = color
        self.font = pygame.font.SysFont('arial', 32)
        
    def draw(self, surface):
        pygame.draw.rect(surface, self.current_color, self.rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=10)
        
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
        
    def is_hovered(self, pos):
        if self.rect.collidepoint(pos):
            self.current_color = self.hover_color
            return True
        self.current_color = self.color
        return False
        
    def is_clicked(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(pos)
        return False

# ---------------------------
# کلاس اصلی بازی (Game)
# ---------------------------
class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Snake Game - Python Edition")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('arial', 20)
        self.title_font = pygame.font.SysFont('arial', 48, bold=True)
        self.max_cells = GRID_WIDTH * GRID_HEIGHT
        self.game_state = "menu"  # menu, options, playing, game_over, win
        self.difficulty = "Normal"  # Easy, Normal, Hard
        self.current_speed = DIFFICULTY_SPEEDS[self.difficulty]
        self.create_menu_buttons()
        self.create_options_buttons()

    def create_menu_buttons(self):
        button_width, button_height = 200, 60
        center_x = WIDTH // 2 - button_width // 2
        
        self.play_button = Button(center_x, 200, button_width, button_height, "Play")
        self.options_button = Button(center_x, 280, button_width, button_height, "Options")
        self.quit_button = Button(center_x, 360, button_width, button_height, "Quit")

    def create_options_buttons(self):
        button_width, button_height = 200, 60
        center_x = WIDTH // 2 - button_width // 2
        
        self.easy_button = Button(center_x, 200, button_width, button_height, "Easy")
        self.normal_button = Button(center_x, 280, button_width, button_height, "Normal", BLUE, DARK_BLUE)
        self.hard_button = Button(center_x, 360, button_width, button_height, "Hard")
        self.back_button = Button(center_x, 440, button_width, button_height, "Back", GRAY, DARK_BLUE)
        
        # برجسته کردن دکمه انتخاب شده
        self.update_difficulty_buttons()

    def update_difficulty_buttons(self):
        # ریست کردن همه دکمه‌ها
        self.easy_button.color = LIGHT_BLUE
        self.normal_button.color = LIGHT_BLUE
        self.hard_button.color = LIGHT_BLUE
        
        # برجسته کردن دکمه انتخاب شده
        if self.difficulty == "Easy":
            self.easy_button.color = GREEN
        elif self.difficulty == "Normal":
            self.normal_button.color = GREEN
        elif self.difficulty == "Hard":
            self.hard_button.color = GREEN

    def set_difficulty(self, difficulty):
        self.difficulty = difficulty
        self.current_speed = DIFFICULTY_SPEEDS[difficulty]
        self.update_difficulty_buttons()

    def handle_menu_events(self):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            # بررسی hover روی دکمه‌ها
            self.play_button.is_hovered(mouse_pos)
            self.options_button.is_hovered(mouse_pos)
            self.quit_button.is_hovered(mouse_pos)
            
            # بررسی کلیک روی دکمه‌ها
            if self.play_button.is_clicked(mouse_pos, event):
                self.start_game()
            elif self.options_button.is_clicked(mouse_pos, event):
                self.game_state = "options"
            elif self.quit_button.is_clicked(mouse_pos, event):
                pygame.quit()
                sys.exit()

    def handle_options_events(self):
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            # بررسی hover روی دکمه‌ها
            self.easy_button.is_hovered(mouse_pos)
            self.normal_button.is_hovered(mouse_pos)
            self.hard_button.is_hovered(mouse_pos)
            self.back_button.is_hovered(mouse_pos)
            
            # بررسی کلیک روی دکمه‌ها
            if self.easy_button.is_clicked(mouse_pos, event):
                self.set_difficulty("Easy")
            elif self.normal_button.is_clicked(mouse_pos, event):
                self.set_difficulty("Normal")
            elif self.hard_button.is_clicked(mouse_pos, event):
                self.set_difficulty("Hard")
            elif self.back_button.is_clicked(mouse_pos, event):
                self.game_state = "menu"

    def handle_game_events(self):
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
                elif event.key == pygame.K_ESCAPE:
                    self.game_state = "menu"

    def start_game(self):
        self.snake = Snake()
        self.food = Food()
        self.game_state = "playing"

    def update_game(self):
        if not self.snake.update():
            return "game_over"

        head = self.snake.get_head_position()
        for i, food_pos in enumerate(self.food.positions):
            if head == food_pos:
                self.food.positions.pop(i)
                self.food.generate_food(1)
                self.snake.grow()
                break

        if self.snake.length >= self.max_cells:
            return "win"

        return "continue"

    def draw_menu(self):
        self.screen.fill(BLACK)
        
        # عنوان بازی
        title_text = self.title_font.render("SNAKE GAME", True, GREEN)
        title_rect = title_text.get_rect(center=(WIDTH//2, 100))
        self.screen.blit(title_text, title_rect)
        
        # نمایش درجه سختی فعلی
        difficulty_text = self.font.render(f"Difficulty: {self.difficulty}", True, WHITE)
        difficulty_rect = difficulty_text.get_rect(center=(WIDTH//2, 150))
        self.screen.blit(difficulty_text, difficulty_rect)
        
        # نمایش سرعت فعلی
        speed_text = self.font.render(f"Speed: {self.current_speed} FPS", True, WHITE)
        speed_rect = speed_text.get_rect(center=(WIDTH//2, 180))
        self.screen.blit(speed_text, speed_rect)
        
        # رسم دکمه‌ها
        self.play_button.draw(self.screen)
        self.options_button.draw(self.screen)
        self.quit_button.draw(self.screen)
        
        # راهنمای کنترل
        controls_text = self.font.render("Controls: Arrow Keys | ESC: Menu", True, WHITE)
        controls_rect = controls_text.get_rect(center=(WIDTH//2, 500))
        self.screen.blit(controls_text, controls_rect)
        
        pygame.display.flip()

    def draw_options(self):
        self.screen.fill(BLACK)
        
        # عنوان Options
        title_text = self.title_font.render("OPTIONS", True, GREEN)
        title_rect = title_text.get_rect(center=(WIDTH//2, 100))
        self.screen.blit(title_text, title_rect)
        
        # زیرعنوان
        subtitle_text = self.font.render("Select Difficulty Level", True, WHITE)
        subtitle_rect = subtitle_text.get_rect(center=(WIDTH//2, 150))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        # نمایش سرعت هر درجه سختی
        speed_info_text = self.font.render(
            f"Easy: {DIFFICULTY_SPEEDS['Easy']} FPS | "
            f"Normal: {DIFFICULTY_SPEEDS['Normal']} FPS | "
            f"Hard: {DIFFICULTY_SPEEDS['Hard']} FPS", 
            True, WHITE
        )
        speed_info_rect = speed_info_text.get_rect(center=(WIDTH//2, 500))
        self.screen.blit(speed_info_text, speed_info_rect)
        
        # رسم دکمه‌های درجه سختی
        self.easy_button.draw(self.screen)
        self.normal_button.draw(self.screen)
        self.hard_button.draw(self.screen)
        self.back_button.draw(self.screen)
        
        pygame.display.flip()

    def draw_game(self):
        self.screen.fill(BLACK)
        pygame.draw.rect(self.screen, WHITE, (0, 0, WIDTH, HEIGHT), 2)

        self.snake.draw(self.screen)
        self.food.draw(self.screen)

        length_text = self.font.render(f"Length: {self.snake.length}/{self.max_cells}", True, WHITE)
        self.screen.blit(length_text, (10, 10))

        progress = (self.snake.length / self.max_cells) * 100
        progress_text = self.font.render(f"Progress: {progress:.1f}%", True, WHITE)
        self.screen.blit(progress_text, (10, 40))
        
        # نمایش درجه سختی در حین بازی
        difficulty_text = self.font.render(f"Difficulty: {self.difficulty}", True, WHITE)
        self.screen.blit(difficulty_text, (WIDTH - difficulty_text.get_width() - 10, 10))
        
        # نمایش سرعت در حین بازی
        speed_text = self.font.render(f"Speed: {self.current_speed} FPS", True, WHITE)
        self.screen.blit(speed_text, (WIDTH - speed_text.get_width() - 10, 40))
        
        if not self.snake.has_moved:
            start_text = self.font.render("Press Arrow Keys to Start", True, WHITE)
            self.screen.blit(start_text, (WIDTH//2 - start_text.get_width()//2, HEIGHT//2))

        pygame.display.flip()

    def show_game_over(self, message):
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        game_over_font = pygame.font.SysFont('arial', 36)
        message_text = game_over_font.render(message, True, WHITE)
        restart_text = self.font.render("Press R to Restart or M for Menu", True, WHITE)

        self.screen.blit(message_text, (WIDTH//2 - message_text.get_width()//2, HEIGHT//2 - 50))
        self.screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 20))
        pygame.display.flip()

        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        waiting = False
                        self.start_game()
                    elif event.key == pygame.K_m:
                        waiting = False
                        self.game_state = "menu"
            # استفاده از یک سرعت ثابت برای صفحه Game Over
            self.clock.tick(10)  # 10 FPS برای صفحه Game Over

    def run(self):
        while True:
            if self.game_state == "menu":
                self.handle_menu_events()
                self.draw_menu()
                
            elif self.game_state == "options":
                self.handle_options_events()
                self.draw_options()
                
            elif self.game_state == "playing":
                self.handle_game_events()
                game_state = self.update_game()
                
                if game_state == "game_over":
                    self.show_game_over("Game Over! - Hit Wall or Self")
                elif game_state == "win":
                    self.show_game_over("You Win! - Map Completed!")
                else:
                    self.draw_game()
            
            # استفاده از سرعت متناسب با درجه سختی
            self.clock.tick(self.current_speed)

# اجرای بازی
if __name__ == "__main__":
    game = Game()
    game.run()