# core/plant.py
import random
from datetime import datetime

# Типы растений: базовые параметры
PLANT_TYPES = {
    "Кактус": {"name": "Кактус", "water_need": 20, "light_need": 80, "base_value": 10, "emoji": "🌵", "rarity": "common"},
    "Орхидея": {"name": "Орхидея", "water_need": 70, "light_need": 60, "base_value": 25, "emoji": "🌸", "rarity": "uncommon"},
    "Бамбук": {"name": "Бамбук", "water_need": 60, "light_need": 50, "base_value": 15, "emoji": "🎍", "rarity": "common"},
    "Роза": {"name": "Роза", "water_need": 80, "light_need": 70, "base_value": 30, "emoji": "🌹", "rarity": "rare"},
    "Лотос": {"name": "Лотос", "water_need": 90, "light_need": 60, "base_value": 50, "emoji": "🌺", "rarity": "epic"},
    "Драконий цветок": {"name": "Драконий цветок", "water_need": 50, "light_need": 90, "base_value": 100, "emoji": "🐉", "rarity": "legendary"},
}

# Гибриды (генерируются при скрещивании)
HYBRID_RECIPES = {
    ("Роза", "Лотос"): {"name": "Кровавый Лотос", "water_need": 85, "light_need": 65, "base_value": 80, "emoji": "🩸", "rarity": "mythic"},
    ("Кактус", "Драконий цветок"): {"name": "Огненный Кактус", "water_need": 30, "light_need": 95, "base_value": 120, "emoji": "🔥", "rarity": "mythic"},
    ("Орхидея", "Бамбук"): {"name": "Бамбуковая Орхидея", "water_need": 65, "light_need": 55, "base_value": 40, "emoji": "🎋", "rarity": "rare"},
}

class Plant:
    def __init__(self, plant_type, name=None, is_hybrid=False, parent1=None, parent2=None):
        self.type = plant_type
        self.name = name or plant_type
        self.is_hybrid = is_hybrid
        self.parents = (parent1, parent2) if is_hybrid else None
        self.water = 50
        self.light = 50
        self.health = 50
        self.age = 0
        self.alive = True
        self.disease = False
        self.disease_type = None  # "fungus", "pests", "wilt"
        self.decor_effect = 0
        self.last_watered = None
        self.last_lit = None
        
        # Пасхалки
        self.is_dream = (self.name == "Её мечта сбылась")
        self.is_acer = (self.name == "Acer")

    def get_emoji(self):
        if not self.alive:
            return "💀"
        base = self._get_base_emoji()
        if self.disease:
            return "🦠"
        if self.health >= 90:
            base += "✨"
        if self.is_dream:
            return "💖"
        if self.is_acer:
            if self.health > 80:
                return "🍂"
            return "🍃"
        return base

    def _get_base_emoji(self):
        if self.is_hybrid and self.type in [h["name"] for h in HYBRID_RECIPES.values()]:
            for recipe in HYBRID_RECIPES.values():
                if recipe["name"] == self.type:
                    return recipe["emoji"]
        return PLANT_TYPES.get(self.type, {}).get("emoji", "🌱")

    def get_config(self):
        """Возвращает параметры роста для текущего типа растения"""
        if self.is_hybrid:
            for recipe in HYBRID_RECIPES.values():
                if recipe["name"] == self.type:
                    return recipe
        return PLANT_TYPES.get(self.type, PLANT_TYPES["Кактус"])

    def get_coin_bonus(self):
        bonus = 1.0
        if self.is_dream:
            bonus = 2.0
        elif self.is_acer:
            bonus = 1.5
        cfg = self.get_config()
        if cfg["rarity"] == "rare":
            bonus *= 1.2
        elif cfg["rarity"] == "epic":
            bonus *= 1.5
        elif cfg["rarity"] == "legendary":
            bonus *= 2.0
        elif cfg["rarity"] == "mythic":
            bonus *= 3.0
        return bonus

    def water_plant(self):
        if self.alive:
            self.water = min(100, self.water + 20)
            self.last_watered = datetime.now()

    def light_plant(self):
        if self.alive:
            self.light = min(100, self.light + 20)
            self.last_lit = datetime.now()

    def cure(self):
        if self.disease:
            self.disease = False
            self.disease_type = None

    def apply_decor_effects(self, decor_effects):
        for effect, value in decor_effects.items():
            if effect == "water_passive":
                self.water = min(100, self.water + value)
            elif effect == "light_passive":
                self.light = min(100, self.light + value)

    def update_daily(self, season, weather, skills, decor_effects):
        if not self.alive:
            return 0, 0

        self.apply_decor_effects(decor_effects)

        # Базовые потери
        water_loss = random.randint(5, 15)
        light_loss = random.randint(5, 15)

        # Навыки
        if "water_saver" in skills:
            water_loss = int(water_loss * (1 - 0.05 * skills["water_saver"]))
        if "sun_worshipper" in skills:
            self.light = min(100, self.light + 3 * skills["sun_worshipper"])

        # Погода
        if weather == "Дождь":
            self.water = min(100, self.water + 20)
            light_loss += 10
        elif weather == "Засуха":
            water_loss += 15
        elif weather == "Солнечно":
            self.light = min(100, self.light + 10)
        elif weather == "Туман":
            light_loss += 15

        # Сезон
        if season == "Зима":
            light_loss += 10
        elif season == "Лето":
            water_loss += 5

        self.water = max(0, self.water - water_loss)
        self.light = max(0, self.light - light_loss)

        # Здоровье
        cfg = self.get_config()
        ideal_w = cfg["water_need"]
        ideal_l = cfg["light_need"]
        w_diff = abs(self.water - ideal_w)
        l_diff = abs(self.light - ideal_l)

        health_change = 0
        coins = 0
        xp = 0

        if w_diff <= 20 and l_diff <= 20:
            health_change = 5
            coins = cfg["base_value"]
            xp = 3
        elif w_diff > 40 or l_diff > 40:
            health_change = -random.randint(8, 12)
        else:
            health_change = 1
            coins = max(1, cfg["base_value"] // 2)
            xp = 1

        # Навык "Зелёный палец"
        if "green_thumb" in skills:
            health_change = int(health_change * (1 + 0.05 * skills["green_thumb"]))

        self.health = max(0, min(100, self.health + health_change))
        if self.health <= 0:
            self.alive = False

        # Болезни
        if self.health < 30 and not self.disease and random.random() < 0.1:
            self.disease = True
            self.disease_type = random.choice(["fungus", "pests", "wilt"])

        self.age += 1
        return int(coins * self.get_coin_bonus()), xp

    def can_breed(self):
        return self.alive and self.health >= 70 and self.age >= 5

    def breed_with(self, other):
        if not self.can_breed() or not other.can_breed():
            return None
        key = tuple(sorted([self.type, other.type]))
        if key in HYBRID_RECIPES:
            hybrid_data = HYBRID_RECIPES[key]
            return Plant(
                plant_type=hybrid_data["name"],
                name=f"{self.name} x {other.name}",
                is_hybrid=True,
                parent1=self.type,
                parent2=other.type
            )
        return None

    def to_dict(self):
        return {
            "type": self.type,
            "name": self.name,
            "is_hybrid": self.is_hybrid,
            "parents": self.parents,
            "water": self.water,
            "light": self.light,
            "health": self.health,
            "age": self.age,
            "alive": self.alive,
            "disease": self.disease,
            "disease_type": self.disease_type,
            "decor_effect": self.decor_effect,
            "last_watered": self.last_watered.isoformat() if self.last_watered else None,
            "last_lit": self.last_lit.isoformat() if self.last_lit else None,
        }

    @classmethod
    def from_dict(cls, data):
        plant = cls(
            plant_type=data["type"],
            name=data["name"],
            is_hybrid=data.get("is_hybrid", False),
            parent1=data.get("parents", [None, None])[0],
            parent2=data.get("parents", [None, None])[1]
        )
        plant.water = data["water"]
        plant.light = data["light"]
        plant.health = data["health"]
        plant.age = data["age"]
        plant.alive = data["alive"]
        plant.disease = data["disease"]
        plant.disease_type = data["disease_type"]
        plant.decor_effect = data["decor_effect"]
        if data["last_watered"]:
            plant.last_watered = datetime.fromisoformat(data["last_watered"])
        if data["last_lit"]:
            plant.last_lit = datetime.fromisoformat(data["last_lit"])
        return plant