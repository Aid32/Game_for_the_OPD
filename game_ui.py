import pygame
from utils import draw_text_with_outline
from constants import SCREEN_WIDTH, SCREEN_HEIGHT


# ======= Класс для управления игровым интерфейсом (счёт, таймер, комбо, жизни) ==========
class GameUI:
    def __init__(self, screen, level_name, total_mischief, level_time_limit=60000):
        self.screen = screen
        self.level_name = level_name
        self.total_mischief = total_mischief
        self.level_time_limit = level_time_limit
        self.level_start_time = pygame.time.get_ticks()

        # Комбо
        self.combo_counter = 0
        self.combo_timer = 0
        self.combo_timeout = 3000
        self.max_combo = 0

        # Шрифты
        self.font = pygame.font.Font(None, 28)
        self.font_big = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 20)
        self.font_fish = pygame.font.Font(None, 32)


        # Позиции элементов
        self.pos_level = (10, 10)
        self.pos_score = (SCREEN_WIDTH - 150, 10)
        self.pos_mischief = (10, 40)
        self.pos_timer = (SCREEN_WIDTH // 2 - 60, 10)
        self.pos_combo = (SCREEN_WIDTH // 2 - 60, 50)
        self.pos_max_combo = (SCREEN_WIDTH // 2 - 50, 85)
        self.pos_progress = (10, 65)
        self.pos_hint = (SCREEN_WIDTH - 120, 40)
        self.pos_hint2 = (SCREEN_WIDTH - 120, 65)
        self.pos_hint3 = (SCREEN_WIDTH - 120, 85)
        self.pos_hide = (10, 90)
        self.pos_lives = (SCREEN_WIDTH - 200, 50)
        self.pos_fish = (SCREEN_WIDTH - 150, 70)

    # Сброс таймера при перезапуске уровня
    def reset_timer(self):
        self.level_start_time = pygame.time.get_ticks()

    # Добавляет очко комбо и возвращает бонус
    def add_combo(self):
        current_time = pygame.time.get_ticks()
        if self.combo_timer > 0 and current_time - self.combo_timer < self.combo_timeout:
            self.combo_counter += 1
        else:
            self.combo_counter = 1
        self.combo_timer = current_time
        if self.combo_counter > self.max_combo:
            self.max_combo = self.combo_counter
        return (self.combo_counter - 1) * 2

    # Возвращает оставшееся время в миллисекундах
    def get_time_left(self):
        elapsed = pygame.time.get_ticks() - self.level_start_time
        return max(0, self.level_time_limit - elapsed)

    def is_time_up(self):
        return self.get_time_left() <= 0

    # Отрисовка всего интерфейса
    def draw(self, score, current_mischief, player_lives, max_lives, collected_fish=0, total_fish=0):

        # Уровень
        draw_text_with_outline(self.screen, f"Уровень: {self.level_name}",
                               self.font, self.pos_level[0], self.pos_level[1], (255, 255, 255))

        # Счёт
        draw_text_with_outline(self.screen, f"⭐ {score}",
                               self.font_big, self.pos_score[0], self.pos_score[1], (255, 215, 0))

        # Прогресс пакостей
        draw_text_with_outline(self.screen, f"Пакости: {current_mischief}/{self.total_mischief}",
                               self.font, self.pos_mischief[0], self.pos_mischief[1], (200, 200, 200))

        # ===== РЫБКИ =====
        if total_fish > 0:
            fish_text = f"🐟 {collected_fish}/{total_fish}"
            draw_text_with_outline(self.screen, fish_text, self.font_big,  # <-- font_big вместо font_small
                                   self.pos_fish[0], self.pos_fish[1], (100, 200, 255))

        # ===== ТАЙМЕР =====
        time_left = self.get_time_left()
        minutes = time_left // 60000
        seconds = (time_left // 1000) % 60
        time_text = f"{minutes:02d}:{seconds:02d}"

        # Цвет таймера
        if time_left < 10000:
            time_color = (255, 50, 50)
        elif time_left < 20000:
            time_color = (255, 200, 50)
        else:
            time_color = (100, 255, 100)

        draw_text_with_outline(self.screen, f"⏱️ {time_text}",
                               self.font_big, self.pos_timer[0], self.pos_timer[1], time_color)

        # ===== КОМБО =====
        if self.combo_counter > 1:
            combo_text = f"🔥 x{self.combo_counter}"
            if self.combo_counter < 5:
                combo_color = (255, 200, 50)
            elif self.combo_counter < 10:
                combo_color = (255, 100, 50)
            else:
                combo_color = (255, 50, 255)
            draw_text_with_outline(self.screen, combo_text,
                                   self.font_big, self.pos_combo[0], self.pos_combo[1], combo_color)

            if self.max_combo > 1:
                draw_text_with_outline(self.screen, f"Рекорд: x{self.max_combo}",
                                       self.font_small, self.pos_max_combo[0], self.pos_max_combo[1], (200, 200, 200))



        # ===== ПОЛОСКА ПРОГРЕССА =====
        progress_width = 150
        progress_height = 15
        progress_x = self.pos_progress[0]
        progress_y = self.pos_progress[1]
        progress_ratio = current_mischief / self.total_mischief if self.total_mischief > 0 else 0

        pygame.draw.rect(self.screen, (50, 50, 50), (progress_x, progress_y, progress_width, progress_height))
        fill_width = int(progress_width * progress_ratio)
        if progress_ratio < 0.3:
            color = (255, 80, 80)
        elif progress_ratio < 0.6:
            color = (255, 200, 80)
        else:
            color = (80, 255, 80)
        pygame.draw.rect(self.screen, color, (progress_x, progress_y, fill_width, progress_height))
        pygame.draw.rect(self.screen, (255, 255, 255), (progress_x, progress_y, progress_width, progress_height), 2)

        draw_text_with_outline(self.screen, f"{int(progress_ratio * 100)}%",
                               self.font, progress_x + progress_width + 10, progress_y - 5, (255, 255, 255))




