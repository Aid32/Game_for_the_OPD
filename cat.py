import pygame
from constants import PLAYER_SPEED, IDLE2_DELAY, SOUND_WALK
from utils import load_animation


class Cat:
    def __init__(self, x, y, sound_manager=None):
        self.x = x
        self.y = y
        self.last_position = (x, y)
        self.sound_manager = sound_manager

        # ========== АНИМАЦИИ ==========
        self.animations = {
            "walk_left": load_animation('Sprite/сущности/cat/walk/left', 'left', 1, 16, scale=2),
            "walk_right": load_animation('Sprite/сущности/cat/walk/right', 'right', 1, 16, scale=2),
            "jump_right": load_animation('Sprite/сущности/cat/jump/jump_right', 'jright', 1, 8, scale=2),
            "jump_left": load_animation('Sprite/сущности/cat/jump/jump_left', 'jleft', 1, 8, scale=2),
            "idle_right": load_animation('Sprite/сущности/cat/idle/стоит_право', 'id_right', 1, 16, scale=2),
            "idle_left": load_animation('Sprite/сущности/cat/idle/стоит_лево', 'id_left', 1, 16, scale=2),
            "idle2_right": load_animation('Sprite/сущности/cat/idle/сидит_право', 's_right', 1, 14, scale=2),
            "idle2_left": [],
            "hit_right": load_animation('Sprite/сущности/cat/hit', 'hit', 1, 4, scale=2),
            "hit_left": [],
            "poop_right": load_animation('Sprite/сущности/cat/poop', 'poop', 1, 8, scale=2),
            "poop_left": []
        }
        self.animations["idle2_left"] = [pygame.transform.flip(f, True, False) for f in self.animations["idle2_right"]]
        self.animations["hit_left"] = [pygame.transform.flip(f, True, False) for f in self.animations["hit_right"]]
        self.animations["poop_left"] = [pygame.transform.flip(f, True, False) for f in self.animations["poop_right"]]
        self.width = self.animations["idle_right"][0].get_width()
        self.height = self.animations["idle_right"][0].get_height()

        # ========== СОСТОЯНИЯ ==========
        self.is_jump = False
        self.jump_count = 6
        self.is_moving = False
        self.facing_right = True
        self.player_level = 0
        self.activity = False

        # ========== СЧЁТЧИКИ АНИМАЦИЙ ==========
        self.walk_anim = 0
        self.idle_anim = 0
        self.jump_anim = 0
        self.idle2_anim = 0
        self.idle_time = 0
        self.poop_anim = 0
        self.is_pooping = False
        self.is_hitting = False
        self.hit_anim = 0
        self.hit_cooldown = 0
        self.hit_flash = 0

        # ========== ПАРАМЕТРЫ ==========
        self.speed = PLAYER_SPEED
        self.IDLE2_DELAY = IDLE2_DELAY
        self.walk_timer = 0
        self.walk_delay = 250

    # ===================== ХИТБОКС =====================
    def get_hitbox(self):
        offset_x = 18
        offset_y = 45
        size_x = self.width - 36
        size_y = self.height - 55
        return pygame.Rect(self.x + offset_x, self.y + offset_y, size_x, size_y)

    # ===================== КОЛЛИЗИИ =====================
    def can_move(self, rect, collision_rects):
        for collision in collision_rects:
            if collision["level"] != self.player_level:
                continue
            if rect.colliderect(collision["rect"]):
                return False
        return True

    # ===================== ДЕЙСТВИЯ =====================
    def hit(self):
        if not self.is_hitting:
            self.is_hitting = True
            self.hit_anim = 0
            self.activity = True
            return True
        return False

    def poop(self):
        if not self.is_pooping:
            self.is_pooping = True
            self.poop_anim = 0
            self.activity = True
            return True
        return False

    def move(self, dx, dy, collision_rects):
        moved = False

        if dx != 0:
            new_rect = self.get_hitbox()
            new_rect.x += dx
            if self.can_move(new_rect, collision_rects):
                self.x += dx
                moved = True
            else:
                return False

        if dy != 0:
            new_rect = self.get_hitbox()
            new_rect.y += dy
            if self.can_move(new_rect, collision_rects):
                self.y += dy
                moved = True
            else:
                return False

        if moved and self.sound_manager:
            self.walk_timer += 1
            if self.walk_timer >= self.walk_delay:
                self.walk_timer = 0
                self.sound_manager.play_walk_sfx(SOUND_WALK)

        return True

    def jump(self, jump_areas):
        player_rect = self.get_hitbox()
        for jump in jump_areas:
            if jump["required_level"] != self.player_level:
                continue
            if player_rect.colliderect(jump["rect"]):
                self.player_level = jump["target_level"]
                self.x = jump["target_x"] - self.width // 2
                self.y = jump["target_y"]
                self.is_jump = True
                self.jump_anim = 0
                self.activity = True
                return True
        return False

    def reset_jump(self):
        if self.jump_count >= -6:
            if self.jump_count > 0:
                self.y -= (self.jump_count ** 2) / 2
            else:
                self.y += (self.jump_count ** 2) / 2
            self.jump_count -= 1
        else:
            self.is_jump = False
            self.jump_count = 6

    # ===================== АНИМАЦИЯ =====================
    def update_animation(self, dt):
        if self.activity:
            self.idle_time = 0
            self.idle2_anim = 0
        else:
            self.idle_time += dt

        if self.hit_flash > 0:
            self.hit_flash -= 1

        if self.is_hitting:
            self.hit_anim += 1
            if self.hit_anim >= 8:
                self.is_hitting = False
                self.hit_anim = 0

        if self.is_pooping:
            self.poop_anim += 1
            if self.poop_anim >= 16:
                self.is_pooping = False
                self.poop_anim = 0

        if not self.is_moving:
            self.walk_timer = 0

    def update_animation_counters(self):
        if self.is_hitting or self.is_pooping:
            return

        if self.is_jump:
            self.jump_anim += 1
        elif self.is_moving:
            self.walk_anim += 1
        else:
            if self.idle_time >= self.IDLE2_DELAY:
                self.idle2_anim += 1
            else:
                self.idle_anim += 1

    def get_current_sprite(self):
        if self.is_pooping:
            frame = min(self.poop_anim // 2, len(self.animations["poop_right"]) - 1)
            return self.animations["poop_right"][frame] if self.facing_right else self.animations["poop_left"][frame]

        if self.is_hitting:
            frame = min(self.hit_anim // 2, len(self.animations["hit_right"]) - 1)
            return self.animations["hit_right"][frame] if self.facing_right else self.animations["hit_left"][frame]

        if self.is_jump:
            frame = min(self.jump_anim // 2, len(self.animations["jump_right"]) - 1)
            return self.animations["jump_right"][frame] if self.facing_right else self.animations["jump_left"][frame]

        if self.is_moving:
            frame = self.walk_anim % len(self.animations["walk_right"])
            return self.animations["walk_right"][frame] if self.facing_right else self.animations["walk_left"][frame]

        if self.idle_time >= self.IDLE2_DELAY:
            frame = self.idle2_anim // 3
            if frame < 8:
                current_frame = frame
            else:
                breathing_frames = [8, 9, 10, 11, 12, 13, 12, 11, 10, 9]
                current_frame = breathing_frames[(frame - 8) % len(breathing_frames)]
            return self.animations["idle2_right"][current_frame] if self.facing_right else self.animations["idle2_left"][current_frame]

        frame = (self.idle_anim // 3) % len(self.animations["idle_right"])
        return self.animations["idle_right"][frame] if self.facing_right else self.animations["idle_left"][frame]

    # ===================== ОТРИСОВКА =====================
    def draw(self, screen, camera_x=0, camera_y=0):
        if self.hit_flash > 0:
            self.hit_flash -= 1
            if self.hit_flash % 6 < 3:
                return

        sprite = self.get_current_sprite()
        screen.blit(sprite, (self.x - camera_x, self.y - camera_y))