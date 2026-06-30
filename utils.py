import pygame
import cv2


# =========== АНИМАЦИИ ===============
def load_animation(folder, prefix, start, end, scale=1):
    frames = []
    for i in range(start, end + 1):
        try:
            img = pygame.image.load(f'{folder}/{prefix}{i}.png')
            if scale != 1:
                img = pygame.transform.scale_by(img, scale)
            frames.append(img)
        except Exception as e:
            surf = pygame.Surface((32, 32))
            surf.fill((150, 100, 200))
            frames.append(surf)
    return frames


# =========== ВИДЕО ==================
def get_video_frame(cap, width=900, height=675):
    success, frame = cap.read()
    if not success:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        success, frame = cap.read()
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame = frame.swapaxes(0, 1)
    pygame_surface = pygame.surfarray.make_surface(frame)
    return pygame.transform.scale(pygame_surface, (width, height))


# ====== ТЕКСТ С ОКАНТОВКОЙ =========================
def draw_text_with_outline(surface, text, font, x, y, color, outline_color=(0, 0, 0), outline_width=2):
    for dx in range(-outline_width, outline_width + 1):
        for dy in range(-outline_width, outline_width + 1):
            if dx != 0 or dy != 0:
                outline_surface = font.render(text, True, outline_color)
                surface.blit(outline_surface, (x + dx, y + dy))
    text_surface = font.render(text, True, color)
    surface.blit(text_surface, (x, y))


# ===== УПРАВЛЕНИЕ ЗВУКОМ ====================
class SoundManager:
    def __init__(self):
        self.current_sound = None
        self.current_type = None
        self.music_volume = 0.5
        self.sfx_volume = 0.7
        self.sfx_cache = {}

        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

    def load_sfx(self, path):
        if path not in self.sfx_cache:
            self.sfx_cache[path] = pygame.mixer.Sound(path)
            self.sfx_cache[path].set_volume(self.sfx_volume)
        return self.sfx_cache[path]

    def play_sfx(self, path):
        if not path:
            return
        sound = self.load_sfx(path)
        if sound:
            sound.set_volume(self.sfx_volume)
            channel = pygame.mixer.find_channel()
            if channel:
                channel.play(sound)

    def play_walk_sfx(self, path):
        if not path:
            return
        sound = self.load_sfx(path)
        if sound:
            sound.set_volume(self.sfx_volume * 0.5)
            channel = pygame.mixer.find_channel()
            if channel:
                channel.play(sound)

    def play_menu_music(self, sound_path):
        self.stop_all()
        if sound_path:
            self.current_sound = pygame.mixer.Sound(sound_path)
            self.current_sound.set_volume(self.music_volume)
            self.current_sound.play(-1)
            self.current_type = "menu"

    def play_level_music(self, sound_path):
        self.stop_all()
        if sound_path:
            self.current_sound = pygame.mixer.Sound(sound_path)
            self.current_sound.set_volume(self.music_volume)
            self.current_sound.play(-1)
            self.current_type = "level"

    def set_music_volume(self, volume):
        self.music_volume = max(0, min(1, volume))
        if self.current_sound:
            self.current_sound.set_volume(self.music_volume)

    def set_sfx_volume(self, volume):
        self.sfx_volume = max(0, min(1, volume))
        for sound in self.sfx_cache.values():
            if sound:
                sound.set_volume(self.sfx_volume)

    def stop_all(self):
        if self.current_sound:
            self.current_sound.stop()
            self.current_sound = None
        self.current_type = None