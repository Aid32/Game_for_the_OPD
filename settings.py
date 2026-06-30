import pygame
import sys
from constants import *
from utils import draw_text_with_outline

pygame.init()

# ========== ШРИФТЫ ==========
font = pygame.font.Font(FONT_PATH, 30)
font_small = pygame.font.Font(FONT_PATH, 24)
font_title = pygame.font.Font(FONT_PATH, 36)

# ========== РЕСУРСЫ ==========
settings_panel_img = pygame.image.load(BTN_PANEL)
btn_back_img = pygame.image.load(BTN_BACK)
menu_bg = pygame.image.load(MENU_BG_IMAGE)
menu_bg = pygame.transform.scale(menu_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))




class SettingsButton:
    def __init__(self, x, y, width, height, text, image=None, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.image = image
        self.action = action
        self.hovered = False

    def draw(self, surface):
        if self.image:
            img = pygame.transform.scale(self.image, (self.rect.width, self.rect.height))
            if self.hovered:
                img.set_alpha(200)
            surface.blit(img, (self.rect.x, self.rect.y))

        text_surface = font.render(self.text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered and self.action:
                return self.action()
        return None


def back_to_menu():
    return "menu"


# ==================== НАСТРОЙКИ ====================
def settings_menu(screen, clock, sound_manager):
    # Вкладки
    tabs = ["Звук", "Управление"]
    current_tab = 0
    tab_buttons = []
    tab_width, tab_height = 150, 40
    for i, tab_name in enumerate(tabs):
        x = 200 + i * (tab_width + 10)
        tab_buttons.append({
            "rect": pygame.Rect(x, 130, tab_width, tab_height),
            "text": tab_name,
            "index": i
        })

    # Кнопка назад
    back_btn = SettingsButton(350, 530, 200, 60, "Назад", btn_back_img, back_to_menu)

    # Ползунки
    music_rect = pygame.Rect(250, 280, 350, 20)
    sfx_rect = pygame.Rect(250, 360, 350, 20)
    dragging_music = False
    dragging_sfx = False

    # Панель
    PANEL_WIDTH, PANEL_HEIGHT = 650, 500
    PANEL_X = (SCREEN_WIDTH - PANEL_WIDTH) // 2
    PANEL_Y = (SCREEN_HEIGHT - PANEL_HEIGHT) // 2

    # Управление
    CONTROLS = [
        ("W", "Движение вверх"),
        ("A", "Движение влево"),
        ("S", "Движение вниз"),
        ("D", "Движение вправо"),
        ("SPACE", "Прыжок"),
        ("E", "Взаимодействие с предметами"),
        ("R", "Спрятаться / вылезти"),
        ("ESC", "Пауза / выход в меню"),
    ]
    KEY_X = PANEL_X + 40
    ARROW_X = PANEL_X + 160
    ACTION_X = PANEL_X + 200
    CONTROLS_Y_START = 220
    CONTROLS_SPACING = 28

    while True:
        # Фон и панель
        screen.blit(menu_bg, (0, 0))
        if settings_panel_img:
            panel_img = pygame.transform.scale(settings_panel_img, (PANEL_WIDTH, PANEL_HEIGHT))
            screen.blit(panel_img, (PANEL_X, PANEL_Y))

        # Заголовок
        title = font_title.render("НАСТРОЙКИ", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 70)))

        # Вкладки
        mouse_pos = pygame.mouse.get_pos()
        for tab in tab_buttons:
            is_active = tab["index"] == current_tab
            color = (150, 150, 200) if is_active else (80, 80, 100)
            if tab["rect"].collidepoint(mouse_pos) and not is_active:
                color = (120, 120, 150)
            pygame.draw.rect(screen, color, tab["rect"])
            pygame.draw.rect(screen, (255, 255, 255), tab["rect"], 2)
            text = font_small.render(tab["text"], True, (255, 255, 255))
            screen.blit(text, text.get_rect(center=tab["rect"].center))

        # Вкладка "Звук"
        if current_tab == 0:
            # Музыка
            music_text = font_small.render("МУЗЫКА", True, (255, 255, 255))
            screen.blit(music_text, music_text.get_rect(center=(SCREEN_WIDTH // 2, 250)))

            pygame.draw.rect(screen, (80, 80, 80), music_rect)
            pygame.draw.rect(screen, (255, 255, 255), music_rect, 2)
            music_knob_x = music_rect.x + (sound_manager.music_volume * music_rect.width)
            pygame.draw.circle(screen, (100, 200, 255), (int(music_knob_x), music_rect.centery), 15)

            music_percent = font_small.render(f"{int(sound_manager.music_volume * 100)}%", True, (200, 200, 200))
            screen.blit(music_percent, (music_rect.x + music_rect.width + 15, music_rect.y - 5))

            # Звуковые эффекты
            sfx_text = font_small.render("ЗВУКИ", True, (255, 255, 255))
            screen.blit(sfx_text, sfx_text.get_rect(center=(SCREEN_WIDTH // 2, 330)))

            pygame.draw.rect(screen, (80, 80, 80), sfx_rect)
            pygame.draw.rect(screen, (255, 255, 255), sfx_rect, 2)
            sfx_knob_x = sfx_rect.x + (sound_manager.sfx_volume * sfx_rect.width)
            pygame.draw.circle(screen, (255, 200, 100), (int(sfx_knob_x), sfx_rect.centery), 15)

            sfx_percent = font_small.render(f"{int(sound_manager.sfx_volume * 100)}%", True, (200, 200, 200))
            screen.blit(sfx_percent, (sfx_rect.x + sfx_rect.width + 15, sfx_rect.y - 5))

        # Вкладка "Управление"
        elif current_tab == 1:
            for i, (key, action) in enumerate(CONTROLS):
                y = CONTROLS_Y_START + i * CONTROLS_SPACING
                key_text = font_small.render(key, True, (255, 215, 0))
                screen.blit(key_text, (KEY_X, y))
                arrow_text = font_small.render("→", True, (200, 200, 200))
                screen.blit(arrow_text, (ARROW_X, y))
                action_text = font_small.render(action, True, (255, 255, 255))
                screen.blit(action_text, (ACTION_X, y))

        # Кнопка назад
        back_btn.draw(screen)
        pygame.display.update()

        # События
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Клик по вкладкам
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for tab in tab_buttons:
                    if tab["rect"].collidepoint(mouse_pos):
                        current_tab = tab["index"]

                # Ползунки
                if music_rect.collidepoint(event.pos):
                    dragging_music = True
                elif sfx_rect.collidepoint(event.pos):
                    dragging_sfx = True

            elif event.type == pygame.MOUSEBUTTONUP:
                dragging_music = False
                dragging_sfx = False

            elif event.type == pygame.MOUSEMOTION:
                if dragging_music:
                    vol = (event.pos[0] - music_rect.x) / music_rect.width
                    vol = max(0, min(1, vol))
                    sound_manager.set_music_volume(vol)
                if dragging_sfx:
                    vol = (event.pos[0] - sfx_rect.x) / sfx_rect.width
                    vol = max(0, min(1, vol))
                    sound_manager.set_sfx_volume(vol)

            # Кнопка назад
            result = back_btn.handle_event(event)
            if result == "menu":
                return

        clock.tick(30)