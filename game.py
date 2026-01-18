# core/game.py
import json
import os
import random
import time
from datetime import datetime
from plant import Plant, PLANT_TYPES, HYBRID_RECIPES

WEATHERS = ["Солнечно", "Дождь", "Туман", "Засуха", "Гроза", "Ветер"]
SEASONS = ["Весна", "Лето", "Осень", "Зима"]

DECOR_ITEMS = {
    "Глиняный горшок": {"cost": 10, "effect": "health_boost", "value": 2},
    "Керамический горшок": {"cost": 30, "effect": "xp_boost", "value": 5},
    "Фонтан": {"cost": 200, "effect": "water_passive", "value": 5},
    "Солнечная панель": {"cost": 150, "effect": "light_passive", "value": 5},
    "Золотой горшок": {"cost": 500, "effect": "coin_boost", "value": 10}
}

ITEMS = {
    "Удобрение": {"type": "consumable", "effect": "health", "value": 15, "cost": 25},
    "Эликсир роста": {"type": "consumable", "effect": "xp", "value": 20, "cost": 40},
    "Анти-вредитель": {"type": "consumable", "effect": "cure", "value": 1, "cost": 30},
    "Семена Кактуса": {"type": "seed", "plant": "Кактус", "cost": 15},
    "Семена Орхидеи": {"type": "seed", "plant": "Орхидея", "cost": 35},
    "Семена Лотоса": {"type": "seed", "plant": "Лотос", "cost": 80},
    "Магический кристалл": {"type": "artifact", "effect": "luck", "value": 10, "cost": 200},
    "Кристалл Мечты": {"type": "dream", "effect": "full_heal", "value": 1, "cost": 0}  # Подарок!
}

SKILLS = {
    "green_thumb": {"name": "Зелёный палец", "desc": "+5% к здоровью", "cost": 5, "level": 0, "max": 10},
    "sun_worshipper": {"name": "Поклонник солнца", "desc": "+3% к свету", "cost": 4, "level": 0, "max": 10},
    "water_saver": {"name": "Экономия воды", "desc": "-5% потерь воды", "cost": 6, "level": 0, "max": 10}
}

class PlantSimulatorGame:
    def __init__(self):
        self.profiles = {}
        self.current_profile = "default"
        self.data = self.create_new_profile()
        self.load_profiles()

    def create_new_profile(self):
        return {
            "coins": 100,
            "diamonds": 0,
            "xp": 0,
            "level": 1,
            "rank": "Новичок",
            "day": 1,
            "season": random.choice(SEASONS),
            "weather": "Солнечно",
            "energy": 10,
            "max_energy": 10,
            "plants": [Plant("Кактус")],
            "inventory": {item: 0 for item in ITEMS},
            "decor": [],
            "achievements": [],
            "skills": {k: 0 for k in SKILLS},
            "bank_balance": 0,
            "journal": [],
            "collection": set(["Кактус"]),
            "last_login": time.time(),
            "settings": {"theme": "light", "notifications": True}
        }

    def load_profiles(self):
        if os.path.exists("plant_profiles.json"):
            try:
                with open("plant_profiles.json", "r", encoding="utf-8") as f:
                    raw_profiles = json.load(f)
                profiles = {}
                for name, data in raw_profiles.items():
                    plants = [Plant.from_dict(p) for p in data.get("plants", [])]
                    collection = set(data.get("collection", ["Кактус"]))
                    profiles[name] = {
                        "coins": data.get("coins", 100),
                        "diamonds": data.get("diamonds", 0),
                        "xp": data.get("xp", 0),
                        "level": data.get("level", 1),
                        "rank": data.get("rank", "Новичок"),
                        "day": data.get("day", 1),
                        "season": data.get("season", random.choice(SEASONS)),
                        "weather": data.get("weather", "Солнечно"),
                        "energy": data.get("energy", 10),
                        "max_energy": data.get("max_energy", 10),
                        "plants": plants,
                        "inventory": data.get("inventory", {item: 0 for item in ITEMS}),
                        "decor": data.get("decor", []),
                        "achievements": data.get("achievements", []),
                        "skills": data.get("skills", {k: 0 for k in SKILLS}),
                        "bank_balance": data.get("bank_balance", 0),
                        "journal": data.get("journal", []),
                        "collection": collection,
                        "last_login": data.get("last_login", time.time()),
                        "settings": data.get("settings", {"theme": "light", "notifications": True})
                    }
                self.profiles = profiles
                if self.current_profile in self.profiles:
                    self.data = self.profiles[self.current_profile]
                else:
                    self.data = self.create_new_profile()
            except Exception as e:
                print(f"Ошибка загрузки: {e}")
                self.data = self.create_new_profile()
        else:
            self.data = self.create_new_profile()

    def save_game(self):
        self.profiles[self.current_profile] = self.data
        profiles_copy = {}
        for name, profile in self.profiles.items():
            profile_copy = profile.copy()
            profile_copy["plants"] = [p.to_dict() for p in profile["plants"]]
            profile_copy["collection"] = list(profile["collection"])
            profiles_copy[name] = profile_copy

        with open("plant_profiles.json", "w", encoding="utf-8") as f:
            json.dump(profiles_copy, f, ensure_ascii=False, indent=2)

    def add_plant(self, plant_type, name=None):
        if len(self.data["plants"]) >= 5:
            return False
        if name is None:
            name = plant_type
        self.data["plants"].append(Plant(plant_type, name))
        self.data["collection"].add(plant_type)
        return True

    def water_all(self):
        if self.data["energy"] < 1:
            return False
        for plant in self.data["plants"]:
            if plant.alive:
                plant.water_plant()
        self.data["energy"] -= 1
        return True

    def light_all(self):
        if self.data["energy"] < 1:
            return False
        for plant in self.data["plants"]:
            if plant.alive:
                plant.light_plant()
        self.data["energy"] -= 1
        return True

    def cure_all(self):
        if self.data["energy"] < 2:
            return False
        cured = False
        for plant in self.data["plants"]:
            if plant.disease:
                plant.cure()
                cured = True
        if cured:
            self.data["energy"] -= 2
            return True
        return False

    def next_day(self):
        self.data["day"] += 1
        self.data["energy"] = self.data["max_energy"]

        # Смена сезона каждые 14 дней
        if self.data["day"] % 14 == 0:
            self.data["season"] = random.choice(SEASONS)

        # Погода
        self.data["weather"] = random.choices(
            WEATHERS, weights=[30, 20, 15, 10, 10, 15]
        )[0]

        # 🌸 ПОДАРОК НА 18 ЯНВАРЯ!
        today = datetime.now()
        is_dream_day = (today.month == 1 and today.day == 18)
        if is_dream_day:
            self.data["weather"] = "Розовое небо"
            for plant in self.data["plants"]:
                if plant.alive:
                    plant.health = min(100, plant.health + 30)
            self.data["inventory"]["Кристалл Мечты"] = self.data["inventory"].get("Кристалл Мечты", 0) + 1
            self.log_event("💖 Сегодня День Мечты! Получен Кристалл Мечты!")

        # Эффекты декора
        decor_effects = {}
        for decor in self.data["decor"]:
            effect = DECOR_ITEMS[decor]["effect"]
            value = DECOR_ITEMS[decor]["value"]
            decor_effects[effect] = decor_effects.get(effect, 0) + value

        total_coins = 0
        total_xp = 0
        for plant in self.data["plants"]:
            if plant.alive:
                coins, xp = plant.update_daily(
                    self.data["season"],
                    self.data["weather"],
                    self.data["skills"],
                    decor_effects
                )
                total_coins += coins
                total_xp += xp

        self.data["coins"] += total_coins
        self.data["xp"] += total_xp

        # Уровень
        new_level = self.data["xp"] // 100 + 1
        if new_level > self.data["level"]:
            self.data["level"] = new_level
            self.data["diamonds"] += 1

        # Ранг
        ranks = ["Новичок", "Садовник", "Эксперт", "Мастер", "Легенда", "Бог Садов", "Хранительница Мечты"]
        if "Её мечта сбылась" in [p.name for p in self.data["plants"]] and self.data["level"] >= 10:
            self.data["rank"] = "Хранительница Мечты"
        else:
            self.data["rank"] = ranks[min(self.data["level"] // 5, len(ranks)-2)]

        # События
        if random.random() < 0.05 and not is_dream_day:
            event = random.choice(["meteor", "magic_rain", "pests"])
            if event == "meteor":
                for p in self.data["plants"]:
                    if p.alive:
                        p.health = max(0, p.health - 20)
            elif event == "magic_rain":
                for p in self.data["plants"]:
                    if p.alive:
                        p.health = min(100, p.health + 20)
            elif event == "pests":
                for p in self.data["plants"]:
                    if p.alive and random.random() < 0.5:
                        p.disease = True

        self.save_game()

    def buy_item(self, item_name):
        cost = ITEMS[item_name]["cost"]
        if self.data["coins"] < cost:
            return False
        self.data["coins"] -= cost
        self.data["inventory"][item_name] = self.data["inventory"].get(item_name, 0) + 1
        self.save_game()
        return True

    def buy_decor(self, decor_name):
        cost = DECOR_ITEMS[decor_name]["cost"]
        if self.data["coins"] < cost:
            return False
        if decor_name in self.data["decor"]:
            return False
        self.data["coins"] -= cost
        self.data["decor"].append(decor_name)
        self.save_game()
        return True

    def upgrade_skill(self, skill_key):
        current = self.data["skills"].get(skill_key, 0)
        if current >= SKILLS[skill_key]["max"]:
            return False
        cost = SKILLS[skill_key]["cost"] * (current + 1)
        if self.data["diamonds"] < cost:
            return False
        self.data["diamonds"] -= cost
        self.data["skills"][skill_key] = current + 1
        self.save_game()
        return True

    def use_item(self, item_name):
        if self.data["inventory"].get(item_name, 0) <= 0:
            return False
        item = ITEMS[item_name]
        if item["type"] == "consumable" or item["type"] == "dream":
            if item["effect"] == "health" or item["effect"] == "full_heal":
                for plant in self.data["plants"]:
                    if plant.alive:
                        if item["effect"] == "full_heal":
                            plant.health = 100
                            plant.disease = False
                        else:
                            plant.health = min(100, plant.health + item["value"])
            elif item["effect"] == "xp":
                self.data["xp"] += item["value"]
            elif item["effect"] == "cure":
                for plant in self.data["plants"]:
                    plant.cure()
            self.data["inventory"][item_name] -= 1
        elif item["type"] == "seed":
            if len(self.data["plants"]) < 5:
                self.add_plant(item["plant"])
                self.data["inventory"][item_name] -= 1
            else:
                return False
        self.save_game()
        return True

    def breed_plants(self, idx1, idx2):
        if idx1 == idx2 or idx1 >= len(self.data["plants"]) or idx2 >= len(self.data["plants"]):
            return False
        plant1 = self.data["plants"][idx1]
        plant2 = self.data["plants"][idx2]
        hybrid = plant1.breed_with(plant2)
        if hybrid and len(self.data["plants"]) < 5:
            self.data["plants"].append(hybrid)
            self.data["collection"].add(hybrid.type)
            self.save_game()
            return True
        return False

    def log_event(self, msg):
        self.data["journal"].append(f"[{datetime.now().strftime('%H:%M')}] {msg}")
        if len(self.data["journal"]) > 50:
            self.data["journal"] = self.data["journal"][-50:]