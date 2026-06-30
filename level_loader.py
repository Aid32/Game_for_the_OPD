import pygame
import pytmx
from constants import SOUND_WALK, SOUND_BREAK, SOUND_POOP, SOUND_FISH, SOUND_HIT, SOUND_GAME_OVER
from cat import Cat
from owner import Owner
from items import Item, Fish
from game_ui import GameUI


def load_level(level_data, sound_manager, screen):
    map_path = level_data["map"]
    level_name = level_data["name"]
    tmx_data = pytmx.load_pygame(map_path)
    music_path = level_data.get("music", None)
    map_width = tmx_data.width * tmx_data.tilewidth
    map_height = tmx_data.height * tmx_data.tileheight

    # ============ КОЛЛИЗИИ ============
    collision_rects = []
    for obj in tmx_data.objects:
        if obj.name == "collision":
            collision_rects.append({
                "rect": pygame.Rect(obj.x, obj.y, obj.width, obj.height),
                "level": int(obj.properties.get("level", 0))
            })

    # ============ СТЕНЫ ============
    wall_rects = []
    for obj in tmx_data.objects:
        if obj.name == "wall":
            wall_rects.append(pygame.Rect(obj.x, obj.y, obj.width, obj.height))

    # ============ ЗОНЫ ПРЫЖКОВ ============
    jump_areas = []
    for obj in tmx_data.objects:
        if obj.name == "jump":
            target_x = obj.properties.get("target_x", obj.x + obj.width // 2)
            target_y = obj.properties.get("target_y", obj.y - 80)
            jump_areas.append({
                "rect": pygame.Rect(obj.x, obj.y, obj.width, obj.height),
                "target_x": int(target_x),
                "target_y": int(target_y),
                "target_level": int(obj.properties.get("level", 1)),
                "required_level": int(obj.properties.get("required_level", 0))
            })

    # ============ ПРЕДМЕТЫ ============
    items = []
    item_data_list = level_data.get("items", [])
    item_visuals = {}
    item_zones = []

    for layer in tmx_data.visible_layers:
        if isinstance(layer, pytmx.TiledObjectGroup) and layer.name == "Items_Visual":
            for obj in layer:
                if hasattr(obj, 'image') and obj.image:
                    item_visuals[obj.name] = obj

    for layer in tmx_data.visible_layers:
        if isinstance(layer, pytmx.TiledObjectGroup) and layer.name == "Items_Zone":
            for obj in layer:
                visual_name = obj.name.replace("_zone", "")
                base_id = visual_name.split("_")[0]
                item_zones.append({
                    "obj": obj,
                    "base_id": base_id,
                    "visual_name": visual_name
                })

    for zone_data in item_zones:
        base_id = zone_data["base_id"]
        visual_name = zone_data["visual_name"]
        zone_obj = zone_data["obj"]
        item_data = next((data for data in item_data_list if data["id"] == base_id), None)
        if item_data:
            visual_obj = item_visuals.get(visual_name) or item_visuals.get(base_id)
            item_copy = item_data.copy()
            item = Item(zone_obj, item_copy, visual_obj)
            item.set_sound_manager(sound_manager)
            items.append(item)

    total_mischief = len(items)

    # ============ РЫБКИ ============
    fish_list = []
    fish_data = level_data.get("fish", [])
    for fish_info in fish_data:
        fish = Fish(fish_info["x"], fish_info["y"], fish_info["id"])
        fish_list.append(fish)
    total_fish = len(fish_list)

    # ============ МЕБЕЛЬ ============
    furniture_objects = []
    for layer in tmx_data.visible_layers:
        if isinstance(layer, pytmx.TiledObjectGroup):
            if layer.name in ["Items_Visual", "Items_Zone", "HidingSpots"]:
                continue
            for obj in layer:
                if hasattr(obj, 'image') and obj.image:
                    furniture_objects.append(obj)

    furniture_rects = [pygame.Rect(obj.x, obj.y, obj.width, obj.height) for obj in furniture_objects]

    # ============ ЗОНЫ УКРЫТИЙ ============
    hiding_zones = []
    for layer in tmx_data.visible_layers:
        if isinstance(layer, pytmx.TiledObjectGroup) and layer.name == "HidingSpots":
            for obj in layer:
                if obj.name == "hiding_zone":
                    hiding_zones.append(pygame.Rect(obj.x, obj.y, obj.width, obj.height))

    # ============ ЗОНЫ СИДЕНИЯ ============
    sit_zones = []
    for obj in tmx_data.objects:
        if obj.name == "sit_zone":
            sit_zones.append({"x": obj.x, "y": obj.y, "width": obj.width, "height": obj.height})

    # ============ СПАВН КОТА ============
    player_x, player_y = 200, 400
    for obj in tmx_data.objects:
        if obj.name == "player_spawn":
            player_x, player_y = obj.x, obj.y
            break

    # ============ ХОЗЯИН ============
    owner = None
    for obj in tmx_data.objects:
        if obj.name == "owner_start":
            owner = Owner(obj.x, obj.y)
            break
    if owner is None:
        owner = Owner(500, 500)

    return {
        "tmx_data": tmx_data,
        "map_width": map_width,
        "map_height": map_height,
        "collision_rects": collision_rects,
        "wall_rects": wall_rects,
        "jump_areas": jump_areas,
        "items": items,
        "total_mischief": total_mischief,
        "fish_list": fish_list,
        "total_fish": total_fish,
        "furniture_objects": furniture_objects,
        "furniture_rects": furniture_rects,
        "hiding_zones": hiding_zones,
        "sit_zones": sit_zones,
        "player_x": player_x,
        "player_y": player_y,
        "owner": owner,
        "level_name": level_name,
        "music_path": music_path
    }