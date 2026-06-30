import pygame
import sys
import pytmx
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, SOUND_WALK, SOUND_BREAK, SOUND_POOP, SOUND_FISH, SOUND_HIT, SOUND_GAME_OVER
from cat import Cat
from pause_menu import PauseMenu
from levels import get_level
from menu import show_victory_screen, show_game_over_screen
from game_ui import GameUI
from level_loader import load_level


def run_game(screen, clock, sound_manager, level_id=1):
    # ============ ЗАГРУЗКА УРОВНЯ ============
    level_data = get_level(level_id)
    level_name = level_data["name"]
    level = load_level(level_data, sound_manager, screen)
    sound_manager.play_level_music(level["music_path"])

    # ============ ПЕРЕМЕННЫЕ ============
    total_mischief = level["total_mischief"]
    current_mischief = 0
    score = 0
    victory_shown = False
    player_lives = 2
    max_lives = 2
    is_hiding = False
    collected_fish = 0

    # ============ КАМЕРА ============
    camera_x = 0
    camera_y = 0

    # ============ КОТ ============
    cat = Cat(level["player_x"], level["player_y"], sound_manager)

    # ============ ХОЗЯИН ============
    owner = level["owner"]
    if owner:
        owner.set_sit_zones(level["sit_zones"])

    # ============ UI ============
    time_limit = 180000 if level_id == 1 else 120000
    ui = GameUI(screen, level_name, total_mischief, time_limit)

    # ============ ПАУЗА ============
    pause_menu = PauseMenu(screen, clock, sound_manager)


    running_game = True
    while running_game:
        screen.fill((0, 0, 0))
        keys = pygame.key.get_pressed()
        dt = clock.get_time()
        cat.is_moving = False
        cat.activity = False

        # ============ КАМЕРА ============
        camera_x = cat.x - SCREEN_WIDTH // 2
        camera_y = cat.y - SCREEN_HEIGHT // 2
        camera_x = max(0, min(camera_x, level["map_width"] - SCREEN_WIDTH))
        camera_y = max(0, min(camera_y, level["map_height"] - SCREEN_HEIGHT))

        # ============ ПОЛ ============
        for layer in level["tmx_data"].visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                for x, y, gid in layer:
                    tile_image = level["tmx_data"].get_tile_image_by_gid(gid)
                    if tile_image:
                        screen.blit(tile_image, (x * level["tmx_data"].tilewidth - camera_x,
                                                 y * level["tmx_data"].tileheight - camera_y))

        # ============ ХОЗЯИН ============
        if owner:
            if not is_hiding:
                cat_rect = cat.get_hitbox()
                owner.update(level["furniture_rects"], level["wall_rects"],
                             SCREEN_WIDTH, SCREEN_HEIGHT, dt, cat_rect)
            else:
                owner.last_known_position = None
                owner.lost_timer = owner.lost_threshold + 1
                owner.anger_decay = 0.08
                owner.update(level["furniture_rects"], level["wall_rects"],
                             SCREEN_WIDTH, SCREEN_HEIGHT, dt, None)

        # ============ ДВИЖЕНИЕ ============
        if not is_hiding:
            moved = False
            if keys[pygame.K_a] and cat.move(-cat.speed, 0, level["collision_rects"]):
                cat.is_moving = True
                cat.facing_right = False
                cat.activity = True
                moved = True
            if keys[pygame.K_d] and cat.move(cat.speed, 0, level["collision_rects"]):
                cat.is_moving = True
                cat.facing_right = True
                cat.activity = True
                moved = True
            if keys[pygame.K_w] and cat.move(0, -cat.speed, level["collision_rects"]):
                cat.is_moving = True
                cat.activity = True
                moved = True
            if keys[pygame.K_s] and cat.move(0, cat.speed, level["collision_rects"]):
                cat.is_moving = True
                cat.activity = True
                moved = True
            if moved:
                sound_manager.play_walk_sfx(SOUND_WALK)

        # ============ УКРЫТИЕ ============
        if keys[pygame.K_r] and level["hiding_zones"]:
            if not is_hiding:
                cat_rect = cat.get_hitbox()
                for zone in level["hiding_zones"]:
                    if cat_rect.colliderect(zone):
                        is_hiding = True
                        cat.last_position = (cat.x, cat.y)
                        cat.x, cat.y = -1000, -1000
                        if owner:
                            owner.last_known_position = None
                            owner.lost_timer = owner.lost_threshold + 1
                            owner.anger_decay = 0.08
                        break
            else:
                is_hiding = False
                cat.x, cat.y = cat.last_position
                if owner:
                    owner.anger_decay = 0.02

        # ============ ВЗАИМОДЕЙСТВИЕ ============
        if keys[pygame.K_e] and not is_hiding:
            cat_rect = cat.get_hitbox()
            for item in level["items"]:
                if item.is_active and not item.is_changed and item.interact(cat_rect):
                    base_score = 0
                    if item.action == "break":
                        base_score = 10
                        sound_manager.play_sfx(SOUND_BREAK)
                        current_mischief += 1
                        cat.hit()
                        if owner:
                            owner.add_anger(30)
                    elif item.action == "spoil":
                        base_score = 15
                        sound_manager.play_sfx(SOUND_POOP)
                        current_mischief += 1
                        cat.poop()
                        if owner:
                            owner.add_anger(20)

                    bonus = ui.add_combo()
                    score += base_score + bonus

                    if current_mischief >= total_mischief and not victory_shown:
                        victory_shown = True
                        result = show_victory_screen(screen, clock, score, current_mischief, total_mischief)
                        if result == "next_level":
                            return run_game(screen, clock, sound_manager, level_id + 1)
                        elif result == "main_menu":
                            return
                    break

        # ============ ВРЕМЯ ============
        if ui.is_time_up() and not victory_shown and current_mischief < total_mischief:
            result = show_game_over_screen(screen, clock, score, current_mischief, total_mischief)
            if result == "retry":
                return run_game(screen, clock, sound_manager, level_id)
            elif result == "main_menu":
                return

        # ============ ПРЫЖОК ============
        if not cat.is_jump:
            if keys[pygame.K_SPACE] and not is_hiding:
                player_rect = cat.get_hitbox()
                for jump in level["jump_areas"]:
                    if jump["required_level"] != cat.player_level:
                        continue
                    if player_rect.colliderect(jump["rect"]):
                        cat.player_level = jump["target_level"]
                        cat.x = jump["target_x"] - cat.width // 2
                        cat.y = jump["target_y"]
                        cat.is_jump = True
                        cat.jump_anim = 0
                        cat.activity = True
                        break
        else:
            cat.reset_jump()

        # ============ РЫБКИ ============
        for fish in level["fish_list"]:
            fish.update(dt)
        if not is_hiding:
            cat_rect = cat.get_hitbox()
            for fish in level["fish_list"]:
                if not fish.collected and fish.rect.colliderect(cat_rect):
                    fish.collect()
                    collected_fish += 1
                    score += 5
                    sound_manager.play_sfx(SOUND_FISH)
                    if collected_fish >= level["total_fish"]:
                        score += 20

        # ============ УРОН ============
        if owner and not is_hiding and hasattr(owner, 'is_attacking') and owner.is_attacking:
            distance = owner.get_distance_to(cat.get_hitbox())
            if distance < owner.attack_range and owner.damage_timer <= 0:
                if not getattr(owner, 'damage_dealt', False):
                    owner.damage_dealt = True
                    owner.damage_timer = 1500
                    player_lives -= 1
                    cat.hit_flash = 20
                    sound_manager.play_sfx(SOUND_HIT)
                    if player_lives <= 0:
                        sound_manager.play_sfx(SOUND_GAME_OVER)
                        result = show_game_over_screen(screen, clock, score, current_mischief, total_mischief)
                        if result == "retry":
                            return run_game(screen, clock, sound_manager, level_id)
                        elif result == "main_menu":
                            return
            else:
                owner.damage_dealt = False

        # ============ АНИМАЦИЯ ============
        cat.update_animation(dt)
        cat.update_animation_counters()

        # ============ СОРТИРОВКА ============
        entities = []
        for obj in level["furniture_objects"]:
            entities.append({"type": "object", "y": obj.y + obj.height, "object": obj})
        if owner:
            entities.append({"type": "owner", "y": owner.y + owner.height, "object": owner})
        if not is_hiding:
            entities.append({"type": "player", "y": cat.y + cat.height})
        entities.sort(key=lambda e: e["y"])

        # ============ ОТРИСОВКА ============
        for entity in entities:
            if entity["type"] == "object":
                obj = entity["object"]
                image = pygame.transform.scale(obj.image, (int(obj.width), int(obj.height)))
                screen.blit(image, (obj.x - camera_x, obj.y - camera_y))
            elif entity["type"] == "owner":
                entity["object"].draw(screen, camera_x, camera_y)
            elif entity["type"] == "player":
                cat.draw(screen, camera_x, camera_y)

        # ============ ПРЕДМЕТЫ ============
        for item in level["items"]:
            item.draw(screen, camera_x, camera_y)
            if item.is_active and not item.is_changed and not is_hiding:
                cat_rect = cat.get_hitbox()
                if item.rect.colliderect(cat_rect):
                    font = pygame.font.Font(None, 24)
                    hint = font.render(item.interact_text, True, (255, 255, 0))
                    hint_rect = hint.get_rect(center=(item.x + item.width // 2 - camera_x, item.y - 30 - camera_y))
                    screen.blit(hint, hint_rect)

        # ============ РЫБКИ ============
        for fish in level["fish_list"]:
            fish.draw(screen, camera_x, camera_y)

        # ============ UI ============
        ui.draw(score, current_mischief, player_lives, max_lives, collected_fish, level["total_fish"])

        # ============ ОБНОВЛЕНИЕ ============
        current_frame = screen.copy()
        pygame.display.update()

        # ============ СОБЫТИЯ ============
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running_game = False
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pause_menu.set_background(current_frame)
                result = pause_menu.run()
                if result == "main_menu":
                    return None
                elif result == "resume":
                    continue
                elif isinstance(result, int):
                    return run_game(screen, clock, sound_manager, result)
                elif result == "levels":
                    continue

        clock.tick(10)

    return None