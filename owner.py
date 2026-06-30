import pygame
import random
from enum import Enum
from utils import load_animation


class OwnerState(Enum):
    CALM = 1
    SUSPICIOUS = 2
    ANGRY = 3
    CHASING = 4


class Owner:
    def __init__(self, x, y):
        self.x = x
        self.y = y

        # ========== АНИМАЦИИ ==========
        self.animations = {
            "walk_right": load_animation('Sprite/сущности/хозяин/walk_man', 'walk', 1, 6, scale=2),
            "walk_left": [],
            "idle_right": load_animation('Sprite/сущности/хозяин/дышит_бок', 'id_bok', 1, 4, scale=2),
            "idle_left": [],
            "run_right": load_animation('Sprite/сущности/хозяин/man_run', 'run', 1, 6, scale=2),
            "run_left": [],
            "sit": load_animation('Sprite/сущности/хозяин/садиться_к_нам', 's', 1, 4, scale=2),
            "drink": load_animation('Sprite/сущности/хозяин/man_drink', 'drink', 1, 12, scale=2),
            "throw": load_animation('Sprite/сущности/хозяин/кидает_кружку', 'k', 1, 9, scale=2),
            "kick": load_animation('Sprite/сущности/хозяин/leg_hit', 'leg_hit', 1, 7, scale=2),
            "kick_left": []
        }
        self.animations["walk_left"] = [pygame.transform.flip(f, True, False) for f in self.animations["walk_right"]]
        self.animations["idle_left"] = [pygame.transform.flip(f, True, False) for f in self.animations["idle_right"]]
        self.animations["run_left"] = [pygame.transform.flip(f, True, False) for f in self.animations["run_right"]]
        self.animations["kick_left"] = [pygame.transform.flip(f, True, False) for f in self.animations["kick"]]
        self.width = self.animations["idle_right"][0].get_width()
        self.height = self.animations["idle_right"][0].get_height()

        # ========== ХИТБОКС ==========
        self.hitbox_offset_x = 45
        self.hitbox_offset_y = 40
        self.hitbox_width = self.width - 90
        self.hitbox_height = self.height - 70

        # ========== ПАРАМЕТРЫ ДВИЖЕНИЯ ==========
        self.speed = 1.5
        self.chase_speed = 7.5

        # ========== СОСТОЯНИЕ ==========
        self.state = OwnerState.CALM
        self.anger_level = 0
        self.anger_decay = 0.05
        self.current_pattern = "idle"
        self.pattern_timer = 0
        self.pattern_duration = random.randint(3000, 8000)
        self.current_frame = 0
        self.facing_left = True
        self.walk_target = None

        # ========== ПАРАМЕТРЫ ПОГОНИ И АТАКИ ==========
        self.sight_range = 400
        self.attack_range = 60
        self.attack_cooldown = 7000
        self.attack_duration = 0
        self.attack_duration_max = 2000
        self.attack_timer = 0
        self.see_timer = 0
        self.see_cooldown = 800
        self.lost_timer = 0
        self.lost_threshold = 5000
        self.last_known_position = None
        self.is_attacking = False
        self.damage_dealt = False
        self.damage_timer = 0

        # ========== ЗОНЫ ДЛЯ СИДЕНИЯ ==========
        self.sit_zones = []
        self.sit_timer = 0
        self.sit_duration = 0


    def get_hitbox(self):
        return pygame.Rect(
            self.x + self.hitbox_offset_x,
            self.y + self.hitbox_offset_y,
            self.hitbox_width,
            self.hitbox_height
        )

    def get_distance_to(self, rect):
        owner_center = (self.x + self.width // 2, self.y + self.height // 2)
        obj_center = (rect.centerx, rect.centery)
        return ((owner_center[0] - obj_center[0]) ** 2 + (owner_center[1] - obj_center[1]) ** 2) ** 0.5

    def get_sprite_list(self):
        pattern = self.current_pattern
        if pattern == "walk":
            return self.animations["walk_left"] if self.facing_left else self.animations["walk_right"]
        elif pattern == "idle":
            return self.animations["idle_left"] if self.facing_left else self.animations["idle_right"]
        elif pattern == "run":
            return self.animations["run_left"] if self.facing_left else self.animations["run_right"]
        elif pattern == "kick":
            return self.animations["kick_left"] if self.facing_left else self.animations["kick"]
        elif pattern in ["sit", "drink", "throw"]:
            return self.animations.get(pattern, self.animations["idle_left"])
        return self.animations["idle_left"]

    def get_current_sprite(self):
        sprite_list = self.get_sprite_list()
        if not sprite_list:
            return pygame.Surface((self.width, self.height))
        frame = int(self.current_frame)
        if frame >= len(sprite_list):
            frame = len(sprite_list) - 1
        return sprite_list[frame]


    def set_sit_zones(self, zones):
        self.sit_zones = zones

    # ===================== ГНЕВ =====================
    def add_anger(self, amount):
        self.anger_level = min(100, self.anger_level + amount)
        if self.anger_level >= 80 and self.state != OwnerState.CHASING:
            self.state = OwnerState.ANGRY
            self.current_pattern = "run"
        elif self.anger_level >= 40 and self.state == OwnerState.CALM:
            self.state = OwnerState.SUSPICIOUS
        elif self.anger_level >= 100 and self.state != OwnerState.CHASING:
            self.state = OwnerState.CHASING

    # ===================== ВИДИМОСТЬ =====================
    def has_line_of_sight(self, cat_rect, wall_rects):
        start_x = self.x + self.width // 2
        start_y = self.y + self.height // 2
        end_x = cat_rect.centerx
        end_y = cat_rect.centery

        for i in range(16):
            t = i / 15
            check_x = start_x + (end_x - start_x) * t
            check_y = start_y + (end_y - start_y) * t
            check_rect = pygame.Rect(check_x - 4, check_y - 4, 8, 8)
            for wall in wall_rects:
                if check_rect.colliderect(wall):
                    return False
        return True

    def can_see_cat(self, cat_rect, wall_rects=None):
        owner_center = (self.x + self.width // 2, self.y + self.height // 2)
        cat_center = (cat_rect.centerx, cat_rect.centery)

        distance = self.get_distance_to(cat_rect)
        if distance > self.sight_range:
            return False

        dx = cat_center[0] - owner_center[0]
        dy = cat_center[1] - owner_center[1]

        if distance < 50:
            return True

        if abs(dx) > abs(dy):
            if dx > 0 and self.facing_left:
                return False
            if dx < 0 and not self.facing_left:
                return False

        if wall_rects and not self.has_line_of_sight(cat_rect, wall_rects):
            return False

        return True

    # ===================== КОЛЛИЗИИ =====================
    def collides_with_any(self, rect, furniture_rects, wall_rects):
        if wall_rects:
            for wall in wall_rects:
                if rect.colliderect(wall):
                    return True
        for furniture in furniture_rects:
            if rect.colliderect(furniture):
                return True
        return False

    # ===================== ПОВЕДЕНИЕ =====================
    def update(self, furniture_rects, wall_rects, screen_width, screen_height, dt, cat_rect=None):
        # Спад гнева
        if self.state != OwnerState.CHASING:
            self.anger_level = max(0, self.anger_level - self.anger_decay)
            if self.anger_level < 40 and self.state == OwnerState.SUSPICIOUS:
                self.state = OwnerState.CALM
            elif self.anger_level < 80 and self.state == OwnerState.ANGRY:
                self.state = OwnerState.SUSPICIOUS

        # Обновление таймеров
        if self.damage_timer > 0:
            self.damage_timer -= dt
        self.pattern_timer += dt
        self.attack_timer += dt
        self.see_timer += dt

        # Запоминание кота
        if cat_rect and self.can_see_cat(cat_rect, wall_rects):
            self.last_known_position = (cat_rect.centerx, cat_rect.centery)
            self.lost_timer = 0
        elif self.last_known_position:
            self.lost_timer += dt

        # Потеря кота в погоне
        if self.state == OwnerState.CHASING:
            if self.lost_timer > self.lost_threshold:
                self.state = OwnerState.ANGRY
                self.last_known_position = None
            elif self.last_known_position and not (cat_rect and self.can_see_cat(cat_rect, wall_rects)):
                target_x, target_y = self.last_known_position
                self.walk_target = (target_x - self.width // 2, target_y - self.height // 2)
                self.current_pattern = "run"

        # Переход в погоню
        if cat_rect and self.state == OwnerState.ANGRY and self.can_see_cat(cat_rect, wall_rects):
            self.state = OwnerState.CHASING

        # Выбор поведения
        if self.state == OwnerState.CALM:
            self.calm_behavior(furniture_rects, wall_rects, screen_width, screen_height, dt)
        elif self.state == OwnerState.SUSPICIOUS:
            self.suspicious_behavior(furniture_rects, wall_rects, screen_width, screen_height, dt)
        elif self.state == OwnerState.ANGRY:
            self.angry_behavior(furniture_rects, wall_rects, screen_width, screen_height, dt)
        elif self.state == OwnerState.CHASING:
            self.chase_behavior(cat_rect, furniture_rects, wall_rects, screen_width, screen_height, dt)

        # Телепорт при застревании
        if self.walk_target and self.state != OwnerState.CHASING:
            dx = self.walk_target[0] - self.x
            dy = self.walk_target[1] - self.y
            if abs(dx) < 10 and abs(dy) < 10:
                self.x = self.walk_target[0]
                self.y = self.walk_target[1]
                self.walk_target = None

    def calm_behavior(self, furniture_rects, wall_rects, screen_width, screen_height, dt):
        # Если хозяин уже сидит
        if self.current_pattern == "sit":
            self.sit_timer += dt
            sprite_list = self.get_sprite_list()
            if self.current_frame < len(sprite_list) - 1:
                self.current_frame += 0.3
            else:
                self.current_frame = len(sprite_list) - 1
            if self.sit_timer >= self.sit_duration:
                self.current_pattern = "idle"
                self.sit_timer = 0
                self.pattern_timer = self.pattern_duration
            return

        if self.pattern_timer >= self.pattern_duration:
            is_in_sit_zone = any(
                pygame.Rect(zone["x"], zone["y"], zone["width"], zone["height"])
                .collidepoint(self.x + self.width // 2, self.y + self.height // 2)
                for zone in self.sit_zones
            )

            if is_in_sit_zone and random.random() < 0.8:
                self.current_pattern = "sit"
                self.pattern_timer = 0
                self.pattern_duration = random.randint(3000, 8000)
                self.sit_duration = random.randint(5000, 12000)
                self.sit_timer = 0
                self.current_frame = 0
            else:
                if self.sit_zones and random.random() < 0.4:
                    self.current_pattern = "walk"
                    self.pattern_timer = 0
                    self.pattern_duration = random.randint(1000, 3000)
                    best_zone = min(self.sit_zones, key=lambda z:
                    ((self.x - z["x"] - z["width"] // 2) ** 2 + (self.y - z["y"] - z["height"] // 2) ** 2) ** 0.5)
                    self.walk_target = (
                        best_zone["x"] + best_zone["width"] // 2 - self.width // 2,
                        best_zone["y"] + best_zone["height"] // 2 - self.height // 2
                    )
                else:
                    self.current_pattern = random.choice(["walk", "idle", "drink"])
                    self.pattern_timer = 0
                    self.pattern_duration = random.randint(3000, 8000)
                    if self.current_pattern == "walk":
                        self.walk_target = self.get_random_walk_target(furniture_rects, wall_rects, screen_width,
                                                                       screen_height)

        if self.current_pattern == "walk" and self.walk_target:
            self.walk_to_target(furniture_rects, wall_rects)

        if self.current_pattern != "sit":
            sprite_list = self.get_sprite_list()
            self.current_frame += 0.5
            if self.current_frame >= len(sprite_list):
                self.current_frame = 0

    def suspicious_behavior(self, furniture_rects, wall_rects, screen_width, screen_height, dt):
        self.speed = 2.0
        if self.pattern_timer >= self.pattern_duration:
            self.current_pattern = random.choice(["walk", "idle"])
            self.pattern_timer = 0
            self.pattern_duration = random.randint(2000, 5000)
            if self.current_pattern == "walk":
                self.walk_target = self.get_random_walk_target(furniture_rects, wall_rects, screen_width, screen_height)

        if self.current_pattern == "walk" and self.walk_target:
            self.walk_to_target(furniture_rects, wall_rects)

        sprite_list = self.get_sprite_list()
        self.current_frame += 0.6
        if self.current_frame >= len(sprite_list):
            self.current_frame = 0

    def angry_behavior(self, furniture_rects, wall_rects, screen_width, screen_height, dt):
        self.speed = 3.0
        if self.pattern_timer >= self.pattern_duration:
            self.current_pattern = "run"
            self.pattern_timer = 0
            self.pattern_duration = random.randint(1000, 3000)

        if self.current_pattern == "run":
            if not self.walk_target or random.random() < 0.01:
                self.walk_target = self.get_random_walk_target(furniture_rects, wall_rects, screen_width, screen_height)
            self.walk_to_target(furniture_rects, wall_rects)

        sprite_list = self.get_sprite_list()
        self.current_frame += 0.7
        if self.current_frame >= len(sprite_list):
            self.current_frame = 0

    def chase_behavior(self, cat_rect, furniture_rects, wall_rects, screen_width, screen_height, dt):
        if not cat_rect and not self.last_known_position:
            self.state = OwnerState.ANGRY
            return

        self.speed = self.chase_speed

        if cat_rect and self.can_see_cat(cat_rect, wall_rects):
            self.walk_target = (cat_rect.centerx - self.width // 2, cat_rect.centery - self.height // 2)
            self.lost_timer = 0
            self.last_known_position = (cat_rect.centerx, cat_rect.centery)
        elif self.last_known_position:
            self.walk_target = (self.last_known_position[0] - self.width // 2,
                                self.last_known_position[1] - self.height // 2)
        else:
            self.state = OwnerState.ANGRY
            return

        self.is_attacking = False
        self.damage_dealt = False

        if self.attack_duration > 0:
            self.attack_duration -= dt
            self.current_pattern = "kick"
            self.is_attacking = True
            self.current_frame += 0.35
            if self.current_frame >= len(self.animations["kick"]):
                self.current_frame = 0
                self.attack_duration = 0
                self.current_pattern = "run"
                self.is_attacking = False
                self.damage_dealt = False
            return

        if cat_rect and self.get_distance_to(
                cat_rect) < self.attack_range and self.attack_timer >= self.attack_cooldown:
            self.attack_duration = self.attack_duration_max
            self.attack_timer = 0
            self.current_pattern = "kick"
            self.current_frame = 0
            self.is_attacking = True
            self.damage_dealt = False
            return

        self.current_pattern = "run"
        self.walk_to_target(furniture_rects, wall_rects)

        if self.walk_target:
            self.facing_left = self.walk_target[0] < self.x

        sprite_list = self.get_sprite_list()
        self.current_frame += 0.8
        if self.current_frame >= len(sprite_list):
            self.current_frame = 0

    # ===================== ДВИЖЕНИЕ К ЦЕЛИ =====================
    def get_random_walk_target(self, furniture_rects, wall_rects, screen_width, screen_height):
        for _ in range(10):
            target_x = random.randint(50, screen_width - self.width - 50)
            target_y = random.randint(50, screen_height - self.height - 50)
            target_rect = pygame.Rect(target_x, target_y, self.width, self.height)
            if not self.collides_with_any(target_rect, furniture_rects, wall_rects):
                return (target_x, target_y)
        return (self.x, self.y)

    def walk_to_target(self, furniture_rects, wall_rects):
        if not self.walk_target:
            return

        target_x, target_y = self.walk_target
        dx, dy = target_x - self.x, target_y - self.y

        if abs(dx) < 5 and abs(dy) < 5:
            self.walk_target = None
            return

        moved = False
        test_rect = self.get_hitbox()

        if abs(dx) >= abs(dy):
            move_x = self.speed if dx > 0 else -self.speed
            test_rect.x += move_x
            if not self.collides_with_any(test_rect, furniture_rects, wall_rects):
                self.x += move_x
                self.facing_left = move_x < 0
                moved = True
            else:
                move_y = self.speed if dy > 0 else -self.speed
                test_rect = self.get_hitbox()
                test_rect.y += move_y
                if not self.collides_with_any(test_rect, furniture_rects, wall_rects):
                    self.y += move_y
                    moved = True

        if not moved and abs(dy) >= abs(dx):
            move_y = self.speed if dy > 0 else -self.speed
            test_rect = self.get_hitbox()
            test_rect.y += move_y
            if not self.collides_with_any(test_rect, furniture_rects, wall_rects):
                self.y += move_y
                moved = True
            else:
                move_x = self.speed if dx > 0 else -self.speed
                test_rect = self.get_hitbox()
                test_rect.x += move_x
                if not self.collides_with_any(test_rect, furniture_rects, wall_rects):
                    self.x += move_x
                    self.facing_left = move_x < 0
                    moved = True

        if not moved:
            if abs(dy) > 0:
                move_y = self.speed if dy > 0 else -self.speed
                test_rect = self.get_hitbox()
                test_rect.y += move_y
                if not self.collides_with_any(test_rect, furniture_rects, wall_rects):
                    self.y += move_y
                    moved = True

            if not moved and abs(dx) > 0:
                move_x = self.speed if dx > 0 else -self.speed
                test_rect = self.get_hitbox()
                test_rect.x += move_x
                if not self.collides_with_any(test_rect, furniture_rects, wall_rects):
                    self.x += move_x
                    self.facing_left = move_x < 0
                    moved = True

        if moved:
            sprite_list = self.get_sprite_list()
            self.current_frame += 0.5
            if self.current_frame >= len(sprite_list):
                self.current_frame = 0
        else:
            self.walk_target = None
            self.current_pattern = "idle"

    # ===================== ОТРИСОВКА =====================
    def draw(self, surface, camera_x=0, camera_y=0):
        sprite = self.get_current_sprite()
        surface.blit(sprite, (self.x - camera_x, self.y - camera_y))
