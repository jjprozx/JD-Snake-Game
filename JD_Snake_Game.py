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
LIGHT_GREEN = (100, 255, 100)
DARK_GREEN = (0, 150, 0)
LIGHT_GRAY = (200, 200, 200)
DROPDOWN_GRAY = (240, 240, 240)
YELLOW = (255, 255, 0)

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
    def __init__(self, initial_count=3):
        self.positions = []
        self.food_count = initial_count
        self.generate_food(initial_count)

    def generate_food(self, count=1):
        for _ in range(count):
            while True:
                position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
                if position not in self.positions:
                    self.positions.append(position)
                    break

    def set_food_count(self, count):
        self.food_count = count
        # تنظیم مجدد غذاها با تعداد جدید
        self.positions = []
        self.generate_food(count)

    def draw(self, surface):
        for pos in self.positions:
            rect = pygame.Rect((pos[0] * GRID_SIZE, pos[1] * GRID_SIZE), (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, RED, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)

# ---------------------------
# کلاس دکمه برای منو
# ---------------------------
class Button:
    def __init__(self, x, y, width, height, text, color=LIGHT_BLUE, hover_color=BLUE, text_color=WHITE, font_size=32):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.current_color = color
        self.font = pygame.font.SysFont('arial', font_size)
        
    def draw(self, surface):
        pygame.draw.rect(surface, self.current_color, self.rect, border_radius=8)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=8)
        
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
# کلاس فیلد ورودی متن
# ---------------------------
class TextInput:
    def __init__(self, x, y, width, height, default_text="", max_length=1):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = default_text
        self.default_text = default_text
        self.active = False
        self.max_length = max_length
        self.font = pygame.font.SysFont('arial', 24)
        
    def draw(self, surface):
        # رنگ پس‌زمینه
        color = YELLOW if self.active else LIGHT_GRAY
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, BLACK, self.rect, 2, border_radius=8)
        
        # متن
        if self.text == "" and not self.active:
            text_surface = self.font.render(self.default_text, True, GRAY)
        else:
            text_surface = self.font.render(self.text, True, BLACK)
        
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
        
        # نشانگر اگر فعال باشد
        if self.active:
            cursor_rect = pygame.Rect(text_rect.right + 2, text_rect.top, 2, text_rect.height)
            pygame.draw.rect(surface, BLACK, cursor_rect)
        
    def handle_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            # فعال/غیرفعال کردن فیلد
            if self.rect.collidepoint(event.pos):
                self.active = True
                if self.text == self.default_text:
                    self.text = ""
            else:
                self.active = False
                if self.text == "":
                    self.text = self.default_text
        
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                self.active = False
                if self.text == "":
                    self.text = self.default_text
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_ESCAPE:
                self.active = False
                if self.text == "":
                    self.text = self.default_text
            else:
                # فقط اعداد را قبول کن
                if event.unicode.isdigit():
                    if len(self.text) < self.max_length:
                        self.text += event.unicode
                        
    def get_value(self):
        if self.text.isdigit():
            return int(self.text)
        return 1  # مقدار پیش‌فرض اگر عدد معتبر نباشد

# ---------------------------
# کلاس منوی کشویی
# ---------------------------
class Dropdown:
    def __init__(self, x, y, width, height, title, options, default_option):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.title = title
        self.options = options
        self.selected_option = default_option
        self.is_open = False
        
    def draw(self, surface):
        # رنگ دکمه اصلی
        main_color = LIGHT_GRAY
        if self.is_open:
            main_color = GRAY
            
        # رسم دکمه اصلی
        main_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(surface, main_color, main_rect, border_radius=8)
        pygame.draw.rect(surface, BLACK, main_rect, 2, border_radius=8)
        
        # متن دکمه اصلی
        font = pygame.font.SysFont('arial', 24)
        text = f"{self.title}: {self.selected_option}"
        text_surface = font.render(text, True, BLACK)
        text_rect = text_surface.get_rect(center=main_rect.center)
        surface.blit(text_surface, text_rect)
        
        # اگر منو باز است، گزینه‌ها را رسم کن
        if self.is_open:
            # پس‌زمینه کل منوی باز شده
            dropdown_rect = pygame.Rect(self.x, self.y, self.width, self.height * (len(self.options) + 1))
            pygame.draw.rect(surface, DROPDOWN_GRAY, dropdown_rect)
            pygame.draw.rect(surface, BLACK, dropdown_rect, 2)
            
            # دوباره دکمه اصلی را روی پس‌زمینه رسم کن
            pygame.draw.rect(surface, GRAY, main_rect, border_radius=8)
            pygame.draw.rect(surface, BLACK, main_rect, 2, border_radius=8)
            surface.blit(text_surface, text_rect)
            
            # رسم گزینه‌ها
            option_font = pygame.font.SysFont('arial', 20)
            for i, option in enumerate(self.options):
                option_rect = pygame.Rect(self.x, self.y + self.height * (i + 1), self.width, self.height)
                
                # رنگ گزینه
                option_color = WHITE
                mouse_pos = pygame.mouse.get_pos()
                if option_rect.collidepoint(mouse_pos):
                    option_color = LIGHT_GRAY
                
                pygame.draw.rect(surface, option_color, option_rect)
                pygame.draw.rect(surface, BLACK, option_rect, 1)
                
                option_text = option_font.render(option, True, BLACK)
                option_text_rect = option_text.get_rect(center=option_rect.center)
                surface.blit(option_text, option_text_rect)
                
    def handle_events(self, pos, event):
        main_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
        # اگر منو باز است، اول گزینه‌ها را بررسی کن
        if self.is_open:
            for i, option in enumerate(self.options):
                option_rect = pygame.Rect(self.x, self.y + self.height * (i + 1), self.width, self.height)
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if option_rect.collidepoint(pos):
                        self.selected_option = option
                        self.is_open = False
                        return True
            
            # اگر روی گزینه‌ای کلیک نشد و روی جایی دیگر کلیک شد، منو را ببند
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not main_rect.collidepoint(pos):
                    self.is_open = False
                    return False
        
        # بررسی کلیک روی دکمه اصلی
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if main_rect.collidepoint(pos):
                self.is_open = not self.is_open
                return True
                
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
        self.food_count = 3  # تعداد پیش‌فرض غذا
        self.create_menu_buttons()
        self.create_options_widgets()

    def create_menu_buttons(self):
        button_width, button_height = 200, 50
        center_x = WIDTH // 2 - button_width // 2
        
        self.play_button = Button(center_x, 250, button_width, button_height, "Play")
        self.options_button = Button(center_x, 320, button_width, button_height, "Options")
        self.quit_button = Button(center_x, 390, button_width, button_height, "Quit")

    def create_options_widgets(self):
        dropdown_width, dropdown_height = 200, 40
        button_width, button_height = 180, 40
        
        # بخش چپ: تنظیمات غذا
        left_section_x = 50
        
        # بخش راست: تنظیمات درجه سختی
        right_section_x = WIDTH - dropdown_width - 50
        
        # وسط پایین: دکمه بازگشت
        center_x = WIDTH // 2 - button_width // 2
        bottom_y = HEIGHT - 80
        
        # بخش چپ - تنظیمات غذا
        self.food_input = TextInput(
            left_section_x, 180, dropdown_width, dropdown_height, 
            str(self.food_count), max_length=1
        )
        
        self.apply_food_button = Button(left_section_x, 240, dropdown_width, dropdown_height, 
                                       "Apply Food Count", LIGHT_GREEN, DARK_GREEN)
        
        # بخش راست - تنظیمات درجه سختی
        self.difficulty_dropdown = Dropdown(
            right_section_x, 180, dropdown_width, dropdown_height,
            "Difficulty", ["Easy", "Normal", "Hard"], self.difficulty
        )
        
        # دکمه بازگشت (وسط پایین)
        self.back_button = Button(center_x, bottom_y, button_width, button_height, "Back to Menu", GRAY, DARK_BLUE)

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
            
            # اول فیلد ورودی را بررسی کن
            self.food_input.handle_events(event)
            
            # سپس منوی کشویی را بررسی کن
            dropdown_handled = False
            if self.difficulty_dropdown.handle_events(mouse_pos, event):
                self.difficulty = self.difficulty_dropdown.selected_option
                self.current_speed = DIFFICULTY_SPEEDS[self.difficulty]
                dropdown_handled = True
            
            # بررسی دکمه‌ها
            self.apply_food_button.is_hovered(mouse_pos)
            self.back_button.is_hovered(mouse_pos)
            
            if self.apply_food_button.is_clicked(mouse_pos, event):
                new_food_count = self.food_input.get_value()
                # محدود کردن به حداکثر 7 غذا
                if 1 <= new_food_count <= 7:
                    self.food_count = new_food_count
                    if hasattr(self, 'food'):
                        self.food.set_food_count(self.food_count)
                else:
                    # اگر عدد خارج از محدوده بود، به مقدار قبلی برگرد
                    self.food_input.text = str(self.food_count)
                    
            if self.back_button.is_clicked(mouse_pos, event):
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
        self.food = Food(self.food_count)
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
        title_rect = title_text.get_rect(center=(WIDTH//2, 120))
        self.screen.blit(title_text, title_rect)
        
        # نمایش تنظیمات فعلی
        settings_text = [
            f"Difficulty: {self.difficulty}",
            f"Food Count: {self.food_count}",
            f"Speed: {self.current_speed} FPS"
        ]
        
        for i, text in enumerate(settings_text):
            setting_surface = self.font.render(text, True, WHITE)
            setting_rect = setting_surface.get_rect(center=(WIDTH//2, 180 + i * 25))
            self.screen.blit(setting_surface, setting_rect)
        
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
        title_rect = title_text.get_rect(center=(WIDTH//2, 80))
        self.screen.blit(title_text, title_rect)
        
        # خط جداکننده وسط
        pygame.draw.line(self.screen, WHITE, (WIDTH//2, 120), (WIDTH//2, HEIGHT - 120), 2)
        
        # بخش چپ - تنظیمات غذا
        food_title = self.font.render("FOOD SETTINGS", True, LIGHT_GREEN)
        food_title_rect = food_title.get_rect(center=(WIDTH//4, 130))
        self.screen.blit(food_title, food_title_rect)
        
        food_help_text = self.font.render("Enter food count (1-7):", True, WHITE)
        food_help_rect = food_help_text.get_rect(center=(WIDTH//4, 160))
        self.screen.blit(food_help_text, food_help_rect)
        
        # بخش راست - تنظیمات درجه سختی
        difficulty_title = self.font.render("DIFFICULTY", True, LIGHT_BLUE)
        difficulty_title_rect = difficulty_title.get_rect(center=(3*WIDTH//4, 130))
        self.screen.blit(difficulty_title, difficulty_title_rect)
        
        difficulty_help_text = self.font.render("Select difficulty level:", True, WHITE)
        difficulty_help_rect = difficulty_help_text.get_rect(center=(3*WIDTH//4, 160))
        self.screen.blit(difficulty_help_text, difficulty_help_rect)
        
        # اول دکمه بازگشت را رسم کن (وسط پایین)
        self.back_button.draw(self.screen)
        
        # سپس ویجت‌ها را رسم کن
        self.food_input.draw(self.screen)
        self.apply_food_button.draw(self.screen)
        self.difficulty_dropdown.draw(self.screen)
        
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
        
        # نمایش تنظیمات در حین بازی
        settings_text = [
            f"Difficulty: {self.difficulty}",
            f"Food: {self.food_count}",
            f"Speed: {self.current_speed} FPS"
        ]
        
        for i, text in enumerate(settings_text):
            setting_surface = self.font.render(text, True, WHITE)
            self.screen.blit(setting_surface, (WIDTH - setting_surface.get_width() - 10, 10 + i * 25))
        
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
            self.clock.tick(10)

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
            
            self.clock.tick(self.current_speed)

# اجرای بازی
if __name__ == "__main__":
    game = Game()
    game.run()