import pygame
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, SOUND_MENU
from menu import main_menu
from game import run_game
from utils import SoundManager


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Кот-проказник")
    icon = pygame.image.load('Sprite/Кот-проказник.png')
    pygame.display.set_icon(icon)
    clock = pygame.time.Clock()
    menu_sound = pygame.mixer.Sound(SOUND_MENU)
    menu_sound.set_volume(0.5)
    sound_manager = SoundManager()
    current_level = 1

    while True:
        sound_manager.play_menu_music(SOUND_MENU)
        main_menu(screen, clock, sound_manager)
        result = run_game(screen, clock, sound_manager, current_level)
        if result is not None:
            current_level = result
        else:
            current_level = 1



if __name__ == "__main__":
    main()