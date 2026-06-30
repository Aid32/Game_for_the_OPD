from constants import SOUND_LEVEL1, SOUND_LEVEL2
LEVELS = [
    {
        "id": 1,
        "name": "Первый этаж",
        "map": "Sprite/фон/первый уровень/lvl1.tmx",
        "items": [
            {"id": "vase", "name": "Ваза", "action": "break", "interact_text": "Нажми E чтобы разбить вазу"},
            {"id": "plant", "name": "Цветок", "action": "break", "interact_text": "Нажми E чтобы сломать цветок"},
            {"id": "food", "name": "Еда", "action": "spoil", "interact_text": "Нажми E чтобы испортить еду"}
        ],
        "music": SOUND_LEVEL1,
        "fish": [
            {"x": 100, "y": 200, "id": "fish_1"},
            {"x": 700, "y": 560, "id": "fish_2"},
            {"x": 760, "y": 150, "id": "fish_3"},
        ]

    },
    {
        "id": 2,
        "name": "Второй этаж",
        "map": "Sprite/фон/второй уровень/lvl2.tmx",
        "items": [
            {"id": "vase", "name": "Ваза", "action": "break", "interact_text": "Нажми E чтобы разбить вазу"},
            {"id": "plant", "name": "Цветок", "action": "break", "interact_text": "Нажми E чтобы сломать цветок"},
            {"id": "food", "name": "Еда", "action": "spoil", "interact_text": "Нажми E чтобы испортить еду"}
        ],
        "music": SOUND_LEVEL2,
        "fish": [
            {"x": 100, "y": 200, "id": "fish_1"},
            {"x": 500, "y": 680, "id": "fish_2"},
            {"x": 500, "y": 150, "id": "fish_3"},
        ]

    }
]

def get_level(level_id):
    for level in LEVELS:
        if level["id"] == level_id:
            return level
    return LEVELS[0]