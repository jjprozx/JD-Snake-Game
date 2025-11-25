import pygame
import random
import sys

# شروع کار با pygame
pygame.init()

# ابعاد صفحه بازی
WIDTH, HEIGHT = 600, 600

# اندازه هر خانه
GRID_SIZE = 20

# تعداد خانه‌های افقی و عمودی
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE

# سرعت بازی (هر ثانیه چند بار مار حرکت کند)
FPS = 10

# رنگ‌های مورد استفاده (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)


# ---------------------------
# کلاس مار (Snake)
# ---------------------------
class Snake:
    def __init__(self):
        # مار از وسط صفحه شروع می‌شود
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        
        # جهت اولیه حرکت: راست
        self.direction = (1, 0)
        
        # طول مار (در ابتدا ۱)
        self.length = 1
        
        # آیا مار حرکت کرده است؟ (برای شروع بازی)
        self.has_moved = False

    # گرفتن موقعیت سر مار
    def get_head_position(self):
        return self.positions[0]

    # بروز رسانی حرکت مار
    def update(self):
        # اگر هنوز کاربر جهت نداده، حرکت نکن
        if not self.has_moved:
            return True
            
        head = self.get_head_position()
        x, y = self.direction

        # ایجاد موقعیت جدید سر
        new_x = head[0] + x
        new_y = head[1] + y
        new_head = (new_x, new_y)

        # برخورد با دیوار
        if new_x < 0 or new_x >= GRID_WIDTH or new_y < 0 or new_y >= GRID_HEIGHT:
            return False

        # برخورد با بدن مار
        if new_head in self.positions[1:]:
            return False

        # اضافه کردن سر جدید به مار
        self.positions.insert(0, new_head)

        # اگر طول مار زیادتر از مقدار مجاز شود، دم را حذف می‌کنیم
        if len(self.positions) > self.length:
            self.positions.pop()

        return True

    # بزرگ شدن مار
    def grow(self):
        self.length += 1

    # تغییر جهت مار
    def change_direction(self, direction):
        # جلوگیری از چرخش ۱۸۰ درجه
        if (direction[0] * -1, direction[1] * -1) != self.direction:
            self.direction = direction
            self.has_moved = True  # کاربر جهت داده، پس مار می‌تواند حرکت کند

    # رسم مار روی صفحه
    def draw(self, surface):
        for i, p in enumerate(self.positions):
            # سر مار سبز - بقیه آبی
            color = GREEN if i == 0 else BLUE

            # ساخت مستطیل به اندازه خانه
            rect = pygame.Rect(
                (p[0] * GRID_SIZE, p[1] * GRID_SIZE),
                (GRID_SIZE, GRID_SIZE)
            )

            # کشیدن مار
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)  # خط دور آن


# ---------------------------
# کلاس غذا (Food)
# ---------------------------
class Food:
    def __init__(self):
        self.positions = []

        # ایجاد 3 غذای اولیه
        self.generate_food(3)

    def generate_food(self, count=1):
        # تولید چند غذا
        for _ in range(count):
            while True:
                # ساخت یک خانه تصادفی
                position = (
                    random.randint(0, GRID_WIDTH - 1),
                    random.randint(0, GRID_HEIGHT - 1)
                )

                # اگر غذای تکراری نباشد
                if position not in self.positions:
                    self.positions.append(position)
                    break

    # کشیدن غذاها
    def draw(self, surface):
        colors = [RED, YELLOW, PURPLE]  # هر غذا رنگ متفاوت

        for i, pos in enumerate(self.positions):
            color = colors[i % len(colors)]

            rect = pygame.Rect(
                (pos[0] * GRID_SIZE, pos[1] * GRID_SIZE),
                (GRID_SIZE, GRID_SIZE)
            )

            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)


# ---------------------------
# کلاس اصلی بازی (Game)
# ---------------------------
class Game:
    def __init__(self):
        # ساخت صفحه
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Snake Game - Python Edition")

        # ساعت برای کنترل FPS
        self.clock = pygame.time.Clock()

        # ساخت مار و غذا
        self.snake = Snake()
        self.food = Food()

        # فونت برای نوشتن متن
        self.font = pygame.font.SysFont('arial', 20)

        # بیشترین طول ممکن مار (تمام خانه‌ها)
        self.max_cells = GRID_WIDTH * GRID_HEIGHT

    # گرفتن ورودی‌ها (کلیدها)
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                # حرکت مار
                if event.key == pygame.K_UP:
                    self.snake.change_direction((0, -1))
                elif event.key == pygame.K_DOWN:
                    self.snake.change_direction((0, 1))
                elif event.key == pygame.K_LEFT:
                    self.snake.change_direction((-1, 0))
                elif event.key == pygame.K_RIGHT:
                    self.snake.change_direction((1, 0))

    # بروز رسانی وضعیت بازی
    def update(self):
        # آپدیت مار
        if not self.snake.update():
            return "game_over"

        # چک کردن خوردن غذا
        head = self.snake.get_head_position()
        for i, food_pos in enumerate(self.food.positions):
            if head == food_pos:
                # حذف غذا و ساخت غذای جدید
                self.food.positions.pop(i)
                self.food.generate_food(1)

                # بزرگ شدن مار
                self.snake.grow()
                break

        # اگر کل صفحه پر شود => برد
        if self.snake.length >= self.max_cells:
            return "win"

        return "continue"

    # رسم صفحه بازی
    def draw(self):
        # پس‌زمینه
        self.screen.fill(BLACK)

        # کشیدن مرز سفید دور صفحه
        pygame.draw.rect(self.screen, WHITE, (0, 0, WIDTH, HEIGHT), 2)

        # رسم مار و غذاها
        self.snake.draw(self.screen)
        self.food.draw(self.screen)

        # نمایش طول مار
        length_text = self.font.render(
            f"Length: {self.snake.length}/{self.max_cells}", True, WHITE
        )
        self.screen.blit(length_text, (10, 10))

        # درصد پیشرفت
        progress = (self.snake.length / self.max_cells) * 100
        progress_text = self.font.render(
            f"Progress: {progress:.1f}%", True, WHITE
        )
        self.screen.blit(progress_text, (10, 40))
        
        # اگر بازی هنوز شروع نشده، پیام نمایش داده شود
        if not self.snake.has_moved:
            start_text = self.font.render(
                "Press Arrow Keys to Start", True, WHITE
            )
            self.screen.blit(
                start_text,
                (WIDTH // 2 - start_text.get_width() // 2, HEIGHT // 2)
            )

        pygame.display.flip()

    # نمایش صفحه باخت/برد
    def show_game_over(self, message):
        # ساخت لایه نیمه‌شفاف
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))

        game_over_font = pygame.font.SysFont('arial', 36)

        # متن پیام
        message_text = game_over_font.render(message, True, WHITE)
        restart_text = self.font.render(
            "Press R to Restart or Q to Quit", True, WHITE
        )

        # قرار دادن متن روی صفحه
        self.screen.blit(
            message_text,
            (WIDTH // 2 - message_text.get_width() // 2, HEIGHT // 2 - 50)
        )
        self.screen.blit(
            restart_text,
            (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 20)
        )
        pygame.display.flip()

        # صبر کردن تا کاربر یکی از کلیدهای R یا Q بزند
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        return "restart"
                    elif event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()

            self.clock.tick(FPS)

    # حلقه اصلی بازی
    def run(self):
        while True:
            self.handle_events()

            game_state = self.update()

            if game_state == "game_over":
                result = self.show_game_over("Game Over! - Hit Wall or Self")

                if result == "restart":
                    self.snake = Snake()
                    self.food = Food()
                    continue
                else:
                    break

            elif game_state == "win":
                result = self.show_game_over("You Win! - Map Completed!")

                if result == "restart":
                    self.snake = Snake()
                    self.food = Food()
                    continue
                else:
                    break

            self.draw()
            self.clock.tick(FPS)


# اجرای بازی
if __name__ == "__main__":
    game = Game()
    game.run()