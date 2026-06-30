import pygame
from constants import SOUND_BREAK, SOUND_POOP


class Item:
    def __init__(self, zone_obj, item_data, visual_obj=None):
        self.id = item_data["id"]
        self.name = item_data["name"]
        self.action = item_data["action"]
        self.interact_text = item_data.get("interact_text", "Нажми E чтобы взаимодействовать")
        self.sound_manager = None
        self.rect = pygame.Rect(zone_obj.x, zone_obj.y, zone_obj.width, zone_obj.height)
        self.x = zone_obj.x
        self.y = zone_obj.y
        self.width = zone_obj.width
        self.height = zone_obj.height

        self.image = None
        if self.id == "food":
            self.image = None
        elif visual_obj and hasattr(visual_obj, 'image') and visual_obj.image:
            self.image = pygame.transform.scale(visual_obj.image, (int(self.width), int(self.height)))

        self.image_after = None
        if self.id == "food":
            path = 'Sprite/предметы/poop.png'
            self.image_after = pygame.image.load(path)
            new_width = int(self.width * 0.5)
            new_height = int(self.height * 0.5)
            self.image_after = pygame.transform.scale(self.image_after, (new_width, new_height))
        else:
            path = f'Sprite/предметы/{self.id}_broken.png'
            self.image_after = pygame.image.load(path)
            self.image_after = pygame.transform.scale(self.image_after, (int(self.width), int(self.height)))

        self.is_active = True
        self.is_changed = False

    def set_sound_manager(self, sound_manager):
        self.sound_manager = sound_manager

    def interact(self, cat_rect):
        if not self.is_active or self.is_changed:
            return False
        if self.rect.colliderect(cat_rect):
            self.execute_action()
            return True
        return False

    def execute_action(self):
        self.is_changed = True
        if self.action == "break":
            if self.sound_manager:
                self.sound_manager.play_sfx(SOUND_BREAK)
        elif self.action == "spoil":
            if self.sound_manager:
                self.sound_manager.play_sfx(SOUND_POOP)

    def draw(self, screen, camera_x=0, camera_y=0):
        if not self.is_active:
            return False
        if self.is_changed and self.image_after:
            screen.blit(self.image_after, (self.x - camera_x, self.y - camera_y))
        elif self.image:
            screen.blit(self.image, (self.x - camera_x, self.y - camera_y))
        return True


class Fish:
    def __init__(self, x, y, fish_id):
        self.x = x
        self.y = y
        self.id = fish_id
        self.width = 32
        self.height = 32
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.collected = False
        self.image = pygame.image.load('Sprite/предметы/fish.png')
        self.image = pygame.transform.scale(self.image, (self.width, self.height))
        self.animation_offset = 0
        self.animation_speed = 0.05
        self.start_y = y

    # Движение вверх-вниз
    def update(self, dt):
        self.animation_offset += dt * self.animation_speed
        self.y = self.start_y + 5 * pygame.math.Vector2(0, 1).rotate(self.animation_offset * 100).y
        self.rect.y = self.y

    def collect(self):
        self.collected = True
        return True

    def draw(self, screen, camera_x=0, camera_y=0):
        if not self.collected:
            screen.blit(self.image, (self.x - camera_x, self.y - camera_y))