# app.py
from flask import Flask, render_template, request, jsonify
import os
import json
from game import PlantSimulatorGame
app = Flask(__name__)
app.secret_key = "secret_key_for_plant_simulator"

# Глобальный объект игры — с защитой от ошибок
try:
    game = PlantSimulatorGame()
    # Если данные не загрузились, создаём новый профиль
    if game.data is None:
        game.data = game.create_new_profile()
except Exception as e:
    print(f"Ошибка инициализации игры: {e}")
    game = PlantSimulatorGame()
    game.data = game.create_new_profile()

# Данные магазина
SHOP_ITEMS = {
    "seeds": [
        {"name": "Семена Кактуса", "cost": 15, "type": "seed"},
        {"name": "Семена Орхидеи", "cost": 35, "type": "seed"},
        {"name": "Семена Лотоса", "cost": 80, "type": "seed"},
        {"name": "Семена Розы", "cost": 50, "type": "seed"},
        {"name": "Семена Драконьего цветка", "cost": 150, "type": "seed"}
    ],
    "items": [
        {"name": "Удобрение", "cost": 25, "type": "consumable"},
        {"name": "Эликсир роста", "cost": 40, "type": "consumable"},
        {"name": "Анти-вредитель", "cost": 30, "type": "consumable"},
        {"name": "Магический кристалл", "cost": 200, "type": "artifact"}
    ],
    "decor": [
        {"name": "Глиняный горшок", "cost": 10},
        {"name": "Керамический горшок", "cost": 30},
        {"name": "Фонтан", "cost": 200},
        {"name": "Солнечная панель", "cost": 150},
        {"name": "Золотой горшок", "cost": 500}
    ],
    "skills": [
        {"name": "Зелёный палец", "key": "green_thumb", "max": 10},
        {"name": "Поклонник солнца", "key": "sun_worshipper", "max": 10},
        {"name": "Экономия воды", "key": "water_saver", "max": 10}
    ]
}

# Достижения
ACHIEVEMENTS = [
    {"id": "first_plant", "name": "Первое растение", "desc": "Посади первое растение"},
    {"id": "perfect_care", "name": "Идеальный уход", "desc": "5 дней подряд идеальный уход"},
    {"id": "hybrid_master", "name": "Гибридизатор", "desc": "Создай 3 гибрида"},
    {"id": "rich", "name": "Богатей", "desc": "Заработай 1000 монет"},
    {"id": "dream_keeper", "name": "Хранительница Мечты", "desc": "Достигни ранга 'Хранительница Мечты'"},
    {"id": "collector", "name": "Коллекционер", "desc": "Собери все растения"}
]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/game_state')
def game_state():
    try:
        # Вычисляем достижения
        achievements = []
        for ach in ACHIEVEMENTS:
            achieved = check_achievement(ach["id"])
            achievements.append({
                "id": ach["id"],
                "name": ach["name"],
                "desc": ach["desc"],
                "achieved": achieved
            })
        
        return jsonify({
            'coins': game.data.get('coins', 100),
            'diamonds': game.data.get('diamonds', 0),
            'energy': game.data.get('energy', 10),
            'max_energy': game.data.get('max_energy', 10),
            'day': game.data.get('day', 1),
            'season': game.data.get('season', 'Весна'),
            'weather': game.data.get('weather', 'Солнечно'),
            'level': game.data.get('level', 1),
            'rank': game.data.get('rank', 'Новичок'),
            'bank_balance': game.data.get('bank_balance', 0),
            'plants': [
                {
                    'emoji': p.get_emoji(),
                    'name': p.name,
                    'health': p.health,
                    'water': p.water,
                    'light': p.light,
                    'alive': p.alive,
                    'is_hybrid': getattr(p, 'is_hybrid', False)
                }
                for p in game.data.get('plants', [])
            ],
            'inventory': {k: v for k, v in game.data.get('inventory', {}).items() if v > 0},
            'decor': game.data.get('decor', []),
            'skills': game.data.get('skills', {}),
            'achievements': achievements,
            'collection': list(game.data.get('collection', set()))
        })
    except Exception as e:
        print(f"Ошибка game_state: {e}")
        return jsonify({'error': 'Ошибка загрузки данных'}), 500

def check_achievement(ach_id):
    try:
        d = game.data
        if ach_id == "first_plant":
            return len(d.get("plants", [])) > 0
        elif ach_id == "perfect_care":
            return d.get("day", 0) >= 5
        elif ach_id == "hybrid_master":
            hybrids = [p for p in d.get("plants", []) if getattr(p, 'is_hybrid', False)]
            return len(hybrids) >= 3
        elif ach_id == "rich":
            return d.get("coins", 0) + d.get("bank_balance", 0) >= 1000
        elif ach_id == "dream_keeper":
            return d.get("rank", "") == "Хранительница Мечты"
        elif ach_id == "collector":
            return len(d.get("collection", set())) >= 6
        return False
    except:
        return False

@app.route('/api/action', methods=['POST'])
def action():
    try:
        action_type = request.json['action']
        
        if action_type == 'water':
            success = game.water_all()
        elif action_type == 'light':
            success = game.light_all()
        elif action_type == 'cure':
            success = game.cure_all()
        elif action_type == 'next_day':
            # Банк: проценты
            if game.data.get("bank_balance", 0) > 0:
                interest = int(game.data["bank_balance"] * 0.05)
                game.data["bank_balance"] += interest
            game.next_day()
            success = True
        elif action_type == 'breed':
            idx1 = request.json['idx1']
            idx2 = request.json['idx2']
            success = game.breed_plants(idx1, idx2)
        else:
            return jsonify({'error': 'Unknown action'}), 400
        
        game.save_game()
        return jsonify({'success': success})
    except Exception as e:
        print(f"Ошибка action: {e}")
        return jsonify({'error': 'Ошибка действия'}), 500

@app.route('/api/shop')
def shop_items():
    return jsonify(SHOP_ITEMS)

@app.route('/api/buy', methods=['POST'])
def buy_item():
    try:
        item_name = request.json['item_name']
        item_type = request.json.get('item_type', 'decor')
        
        # Найдём предмет
        found = False
        cost = 0
        for category in SHOP_ITEMS.values():
            for item in category:
                if item['name'] == item_name:
                    cost = item['cost']
                    found = True
                    break
            if found:
                break
        
        if not found:
            return jsonify({'success': False, 'message': 'Предмет не найден'})
        
        if game.data.get('coins', 0) < cost:
            return jsonify({'success': False, 'message': 'Недостаточно монет'})
        
        # Покупка
        if item_type == 'seed':
            if len(game.data.get('plants', [])) >= 5:
                return jsonify({'success': False, 'message': 'Максимум 5 растений'})
            plant_type = item_name.replace("Семена ", "")
            game.add_plant(plant_type, plant_type)
            game.data['coins'] -= cost
        elif item_type == 'consumable':
            inv = game.data.get('inventory', {})
            inv[item_name] = inv.get(item_name, 0) + 1
            game.data['inventory'] = inv
            game.data['coins'] -= cost
        elif item_type == 'decor':
            decor = game.data.get('decor', [])
            if item_name in decor:
                return jsonify({'success': False, 'message': 'Уже куплено'})
            decor.append(item_name)
            game.data['decor'] = decor
            game.data['coins'] -= cost
        elif item_type == 'skill':
            skill_key = request.json['skill_key']
            skills = game.data.get('skills', {})
            current = skills.get(skill_key, 0)
            if current >= 10:
                return jsonify({'success': False, 'message': 'Макс. уровень'})
            cost = 5 * (current + 1)
            if game.data.get('diamonds', 0) < cost:
                return jsonify({'success': False, 'message': 'Недостаточно алмазов'})
            game.data['diamonds'] -= cost
            skills[skill_key] = current + 1
            game.data['skills'] = skills
        
        game.save_game()
        return jsonify({'success': True, 'message': f'Куплено: {item_name}'})
    except Exception as e:
        print(f"Ошибка покупки: {e}")
        return jsonify({'success': False, 'message': 'Ошибка покупки'})

@app.route('/api/use_item', methods=['POST'])
def use_item():
    try:
        item_name = request.json['item_name']
        success = game.use_item(item_name)
        game.save_game()
        return jsonify({'success': success})
    except Exception as e:
        print(f"Ошибка использования: {e}")
        return jsonify({'success': False, 'message': 'Ошибка использования'})

@app.route('/api/bank', methods=['POST'])
def bank_action():
    try:
        action = request.json['action']
        amount = request.json['amount']
        
        if action == 'deposit':
            if game.data.get('coins', 0) < amount:
                return jsonify({'success': False, 'message': 'Недостаточно монет'})
            game.data['coins'] -= amount
            game.data['bank_balance'] = game.data.get('bank_balance', 0) + amount
        elif action == 'withdraw':
            if game.data.get('bank_balance', 0) < amount:
                return jsonify({'success': False, 'message': 'Недостаточно в банке'})
            game.data['bank_balance'] -= amount
            game.data['coins'] = game.data.get('coins', 0) + amount
        
        game.save_game()
        return jsonify({'success': True})
    except Exception as e:
        print(f"Ошибка банка: {e}")
        return jsonify({'success': False, 'message': 'Ошибка операции'})

@app.route('/api/code', methods=['POST'])
def activate_code():
    try:
        code = request.json['code'].strip().lower()
        d = game.data
        success = False
        msg = ""

        if code == "dream<3":
            d["coins"] = d.get("coins", 0) + 100
            d["xp"] = d.get("xp", 0) + 50
            for plant in d.get("plants", []):
                if getattr(plant, 'alive', False):
                    plant.health = 100
                    plant.disease = False
            success = True
            msg = "💖 Мечта сбылась!"
        elif code == "acer2026":
            d["diamonds"] = d.get("diamonds", 0) + 10
            collection = d.get("collection", set())
            for pt in ["Орхидея", "Бамбук", "Роза", "Лотос", "Драконий цветок"]:
                collection.add(pt)
            d["collection"] = collection
            success = True
            msg = "✨ Привет, Acer!"
        else:
            msg = "Неизвестный код"

        if success:
            game.save_game()
        return jsonify({'success': success, 'message': msg})
    except Exception as e:
        print(f"Ошибка кода: {e}")
        return jsonify({'success': False, 'message': 'Ошибка активации'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)