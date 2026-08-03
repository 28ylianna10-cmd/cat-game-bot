import telebot
from telebot import types
import sqlite3
import random
import time
from datetime import datetime

TOKEN = "8848785028:AAGsdlP4aYLoxCNDMHhhDfBjlFtg-oZfH_M"

bot = telebot.TeleBot(TOKEN)

# =============== БАЗА ===============

conn = sqlite3.connect("cat_game.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users(
    user_id INTEGER PRIMARY KEY,
    paws INTEGER DEFAULT 0,
    lives INTEGER DEFAULT 3,
    hunger INTEGER DEFAULT 0,
    happiness INTEGER DEFAULT 0,
    comfort INTEGER DEFAULT 0,
    bond INTEGER DEFAULT 0,
    last_decay INTEGER DEFAULT 0,
    last_task_reset TEXT DEFAULT ''
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS inventory(
    user_id INTEGER,
    item TEXT,
    amount INTEGER DEFAULT 0
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS daily_tasks(
    user_id INTEGER,
    task TEXT,
    PRIMARY KEY(user_id, task)
)
""")

conn.commit()

# =============== МАГАЗИН ===============

food_shop = {
    "🍉 Арбуз": (2, 1),
    "🍎 Яблоко": (3, 1),
    "🥛 Молоко": (6, 2),
    "🧀 Сыр": (7, 2),
    "🥚 Яйцо": (9, 3),
    "🍳 Приготовленное яйцо": (10, 3),
    "🦐 Креветки": (13, 4),
    "🦪 Моллюски": (14, 4),
    "🍖 Мясо": (16, 5),
    "🦃 Индейка": (18, 6),
    "🐇 Кролик": (19, 6),
    "🍗 Курица": (21, 7),
    "🥩 Говядина": (23, 7),
    "🐟 Рыба": (24, 8)
}

toy_shop = {
    "🪶 Перо": (3, 1),
    "🧶 Клубок": (7, 2),
    "🧸 Мягкая игрушка": (9, 3),
    "🖱️ Игрушечная мышка": (12, 4),
    "⚽ Мячик": (15, 5),
    "🐭 Мышка с перьями": (18, 6),
    "🦋 Игрушка-бабочка": (21, 7),
    "🪀 Интерактивная игрушка": (24, 8)
}

decor_shop = {
    "🌱 Растение": (40, 1),
    "🕯️ Свеча": (30, 1),
    "💡 Лампочка": (60, 1),
    "🧸 Игрушка для комнаты": (45, 1),
}

furniture_shop = {
    "🪑 Стул": (65, 2),
    "🛏️ Лежанка": (50, 3),
    "🖼️ Картина": (50, 2),
    "🛋️ Кресло": (85, 4),
    "🪟 Окошко": (120, 4),
    "🛋️ Диван": (100, 5),
    "🗄️ Шкаф": (130, 5),
}

# =============== ЗАДАНИЯ ===============

tasks = [
    ("🚶 5 000 шагов", 10),
    ("🚶 10 000 шагов", 15),
    ("🏋️ 20 мин тренировки", 15),
    ("🏋️ 30 мин тренировки", 20),
    ("🧘 10 мин йоги", 5),
    ("🧘 20 мин йоги", 10),
    ("🥗 ПП приём пищи", 20),
    ("🌙 Лечь спать вовремя", 10),
    ("🍔 Без фастфуда", 15),
    ("💧 Вода 1,5 л", 15),
    ("💄 Уход за собой", 5),
    ("🧹 10 мин уборки", 5),
    ("📵 Час без телефона", 5),
    ("📚 20 мин чтения", 5),
    ("🧘 5 мин медитации", 5),
]

quests = [
    "💧 Выпей 1,5 л воды",
    "📖 Прочитай 5 страниц",
    "🧘 5 минут медитации",
    "🌿 Выйди на улицу и найди что-то красивое",
    "📵 30 минут без соцсетей",
    "💌 Напиши себе добрые слова",
    "🌙 Вспомни 3 приятных момента дня",
]

# =============== ДЕРЗКИЕ ФРАЗЫ ===============

def hunger_phrase(h):
    phrases = {
        8: [
            "Жизнь прекрасна. Особенно после рыбы 😼",
            "Сыт, доволен, готов ничего не делать."
        ],
        7: ["Пока всё хорошо. Не испорть это."],
        6: ["Я ещё терплю."],
        5: [
            "Жить можно. Но без энтузиазма.",
            "Начинаю подозревать нехватку еды 👀"
        ],
        4: ["Желудок уже пишет жалобу."],
        3: [
            "Я уже посматриваю на шторы 👀",
            "Ещё немного — и начну есть декор 😾"
        ],
        2: [
            "Это не голод. Это трагедия 😾",
            "Срочно еду. Иначе пострадает мебель."
        ],
        1: [
            "Последние силы покидают великого котика 😿",
            "Я вижу свет… и он похож на курицу 🍗"
        ],
        0: [
            "ГОЛОДНОЕ ВОССТАНИЕ ОБЪЯВЛЕНО 😾",
            "Котик официально недоволен персоналом.",
            "Я уже написал жалобу в профсоюз котов 😼"
        ]
    }
    return random.choice(phrases[h])

task_replies = [
    "Ну наконец-то ты пошевелилась 😼",
    "Я уже готовился лежать голодным.",
    "Ладно, засчитываю. Но без фанатизма.",
    "Неплохо. Котик впечатлён… чуть-чуть 😏",
]
buy_replies = [
    "Ого, тратишь лапки на меня? Подозрительно 😼",
    "Это уже похоже на заботу.",
    "Мой уровень роскоши растёт ✨",
    "Наконец-то нормальные покупки."
]

play_replies = [
    "Котик носится по комнате 😻",
    "Вот это я понимаю — веселье!",
    "Я делаю вид, что не слишком счастлив 😼"
]

feed_replies = {
    "🍉 Арбуз": "Это… еда? Спорный вопрос 😒",
    "🍎 Яблоко": "Я кот, а не фруктовая корзина 😾",
    "🥛 Молоко": "Ну вот, разговор пошёл 😼",
    "🍖 Мясо": "Уважение частично восстановлено 😼",
    "🍗 Курица": "Я прощаю тебе многое 🍗",
    "🐟 Рыба": "МУР. НАКОНЕЦ-ТО НОРМАЛЬНАЯ ЕДА 🐟"
}

# =============== ВСПОМОГАТЕЛЬНОЕ ===============

def get_user(uid):
    cur.execute("SELECT * FROM users WHERE user_id=?", (uid,))
    user = cur.fetchone()

    if not user:
        today = datetime.now().strftime("%Y-%m-%d")
        now = int(time.time())

        cur.execute(
            "INSERT INTO users(user_id,last_decay,last_task_reset) VALUES(?,?,?)",
            (uid, now, today)
        )
        conn.commit()
        return get_user(uid)

    return user

def add_paws(uid, amount):
    cur.execute("UPDATE users SET paws = paws + ? WHERE user_id=?", (amount, uid))
    conn.commit()

def add_item(uid, item):
    cur.execute("SELECT amount FROM inventory WHERE user_id=? AND item=?", (uid, item))
    row = cur.fetchone()

    if row:
        cur.execute(
            "UPDATE inventory SET amount = amount + 1 WHERE user_id=? AND item=?",
            (uid, item)
        )
    else:
        cur.execute(
            "INSERT INTO inventory(user_id,item,amount) VALUES(?,?,1)",
            (uid, item)
        )

    conn.commit()

def bar(v):
    return "█" * v + "░" * (8 - v)

def reset_daily_tasks(uid):
    today = datetime.now().strftime("%Y-%m-%d")

    cur.execute("SELECT last_task_reset FROM users WHERE user_id=?", (uid,))
    last = cur.fetchone()[0]

    if last != today:
        cur.execute("DELETE FROM daily_tasks WHERE user_id=?", (uid,))
        cur.execute(
            "UPDATE users SET last_task_reset=? WHERE user_id=?",
            (today, uid)
        )
        conn.commit()

def update_cat(uid):
    cur.execute(
        "SELECT hunger, happiness, last_decay FROM users WHERE user_id=?",
        (uid,)
    )
    hunger, happiness, last_decay = cur.fetchone()

    now = int(time.time())

    hours = (now - last_decay) // 3600

    hunger_loss = hours // 3
    happy_loss = hours // 4

    if hunger_loss > 0 or happy_loss > 0:
        hunger = max(hunger - hunger_loss, 0)
        happiness = max(happiness - happy_loss, 0)

        cur.execute(
            "UPDATE users SET hunger=?, happiness=?, last_decay=? WHERE user_id=?",
            (hunger, happiness, now, uid)
        )
        conn.commit()

# =============== МЕНЮ ===============

def main_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("🐈‍⬛ Котик", "📋 Задания")
    kb.row("🛍 Магазин", "🎒 Инвентарь")
    kb.row("🎲 Котоквест", "⚙️ Прочее")
    return kb
    # =============== СТАРТ ===============

@bot.message_handler(commands=['start'])
def start(msg):
    get_user(msg.chat.id)

    text = """
🐈‍⬛ КОТИК ТОЖЕ СТАРАЕТСЯ

Добро пожаловать в марафон,
где забота о себе превращается в игру 💗

🌱 У тебя пока:

🐾 0 лапок
❤️ 3 жизни
🍉 0/8 голода
🧶 0/8 счастья
🏠 0/8 комфорта
💗 0/200 привязанности

Белый котик уже ждёт тебя ✨
"""

    bot.send_message(msg.chat.id, text, reply_markup=main_menu())

# =============== КОТИК ===============

@bot.message_handler(func=lambda m: m.text == "🐈‍⬛ Котик")
def cat_info(msg):
    update_cat(msg.chat.id)
    u = get_user(msg.chat.id)

    mood = hunger_phrase(u[3])

    text = f"""
🐈‍⬛ ТВОЙ КОТИК

🐾 Лапки: {u[1]}
❤️ Жизни: {u[2]}

🍉 Голод: {bar(u[3])} {u[3]}/8
🧶 Счастье: {bar(u[4])} {u[4]}/8
🏠 Комфорт: {bar(u[5])} {u[5]}/8

💗 Привязанность: {u[6]}/200
⭐ Уровень: 1

😾 {mood}
"""

    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🍽 Покормить", callback_data="feed_menu"))
    kb.add(types.InlineKeyboardButton("🎮 Поиграть", callback_data="play_menu"))

    bot.send_message(msg.chat.id, text, reply_markup=kb)

# =============== ЗАДАНИЯ ===============

task_texts = {
    "🚶 5 000 шагов": "Ну наконец-то ты пошевелилась 😼",
    "🚶 10 000 шагов": "Даже я бы столько не прошёл. Хотя у меня четыре лапы 😏",
    "🏋️ 20 мин тренировки": "Пыхти дальше, я наблюдаю 👀",
    "🏋️ 30 мин тренировки": "Вот это я понимаю — не только открывать холодильник 😼",
    "🧘 10 мин йоги": "Ты тянешься, а я и так гибкий 😼",
    "🧘 20 мин йоги": "Попробуй ещё мурлыкать для полного эффекта 😼",
    "🥗 ПП приём пищи": "Фастфуд не обнаружен. Подозрительно 😼",
    "🌙 Лечь спать вовремя": "Редкий случай: ты не воюешь с телефоном до 3 ночи 😼",
    "🍔 Без фастфуда": "Сила воли обнаружена 🔍",
    "💧 Вода 1,5 л": "Пить воду — это не подвиг, но ладно 💧",
    "💄 Уход за собой": "Котик одобряет заботу о себе ✨",
    "🧹 10 мин уборки": "Я только что всё разбросал, между прочим 😼",
    "📵 Час без телефона": "Ого. Ты победила бесконечную ленту 😳",
    "📚 20 мин чтения": "Умнеешь. Становится страшно 😼",
    "🧘 5 мин медитации": "Котик тоже задумчиво смотрит в стену 🧘"
}

@bot.message_handler(func=lambda m: m.text == "📋 Задания")
def tasks_menu(msg):
    reset_daily_tasks(msg.chat.id)

    kb = types.InlineKeyboardMarkup()

    for i, (name, reward) in enumerate(tasks):
        cur.execute(
            "SELECT 1 FROM daily_tasks WHERE user_id=? AND task=?",
            (msg.chat.id, name)
        )
        done = cur.fetchone()

        text = f"✅ {name}" if done else f"{name} (+{reward}🐾)"

        kb.add(types.InlineKeyboardButton(text, callback_data=f"task_{i}"))

    bot.send_message(msg.chat.id, "📋 Ежедневные задания", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("task_"))
def task_done(call):
    reset_daily_tasks(call.message.chat.id)

    index = int(call.data.split("_")[1])
    name, reward = tasks[index]

    cur.execute(
        "SELECT 1 FROM daily_tasks WHERE user_id=? AND task=?",
        (call.message.chat.id, name)
    )

    if cur.fetchone():
        bot.answer_callback_query(call.id, "Уже выполнено сегодня 🌱")
        return

    cur.execute(
        "INSERT INTO daily_tasks(user_id,task) VALUES(?,?)",
        (call.message.chat.id, name)
    )

    add_paws(call.message.chat.id, reward)
    conn.commit()

    reply = task_texts.get(name, "Ладно, засчитываю 😼")

    bot.answer_callback_query(call.id, f"+{reward} 🐾")
    bot.send_message(call.message.chat.id, reply)

# =============== МАГАЗИН ===============

furniture_replies = {
    "🪑 Стул": "Теперь мне есть с чего смотреть на тебя свысока 😼",
    "🛏️ Лежанка": "Наконец-то место для профессионального лежания 😌",
    "🖼️ Картина": "Интерьер становится подозрительно стильным ✨",
    "🛋️ Кресло": "Это МОЁ кресло. Даже не спорь 😼",
    "🪟 Окошко": "Теперь я могу судить голубей с комфортом 👀",
    "🛋️ Диван": "Отлично. Теперь это МОЙ диван 😼",
    "🗄️ Шкаф": "Я всё равно буду сидеть на коробке 😼"
}
decor_replies = {
    "🌱 Растение": "Интересно, через сколько я его уроню 🌱😼",
    "🕯️ Свеча": "Уютно. И немного подозрительно 🕯️",
    "💡 Лампочка": "О, теперь видно мои великолепные усы ✨",
    "🧸 Игрушка для комнаты": "Ещё одна вещь, которую можно стащить 😼"
}

@bot.message_handler(func=lambda m: m.text == "🛍 Магазин")
def shop(msg):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🍉 Еда", callback_data="shop_food"))
    kb.add(types.InlineKeyboardButton("🧶 Игрушки", callback_data="shop_toys"))
    kb.add(types.InlineKeyboardButton("🪴 Декор", callback_data="shop_decor"))
    kb.add(types.InlineKeyboardButton("🛋 Мебель", callback_data="shop_furniture"))

    bot.send_message(msg.chat.id, "🛍 Магазин котика", reply_markup=kb)

def make_shop_kb(shop_dict, prefix):
    kb = types.InlineKeyboardMarkup()

    for item, (price, value) in shop_dict.items():
        kb.add(types.InlineKeyboardButton(
            f"{item} — {price} 🐾",
            callback_data=f"{prefix}_{item}"
        ))

    return kb

@bot.callback_query_handler(func=lambda c: c.data == "shop_food")
def shop_food(call):
    bot.send_message(call.message.chat.id, "🍉 Еда", reply_markup=make_shop_kb(food_shop, "buyfood"))

@bot.callback_query_handler(func=lambda c: c.data == "shop_toys")
def shop_toys(call):
    bot.send_message(call.message.chat.id, "🧶 Игрушки", reply_markup=make_shop_kb(toy_shop, "buytoy"))

@bot.callback_query_handler(func=lambda c: c.data == "shop_decor")
def shop_decor(call):
    bot.send_message(call.message.chat.id, "🪴 Декор", reply_markup=make_shop_kb(decor_shop, "buydecor"))

@bot.callback_query_handler(func=lambda c: c.data == "shop_furniture")
def shop_furniture(call):
    bot.send_message(call.message.chat.id, "🛋 Мебель", reply_markup=make_shop_kb(furniture_shop, "buyfurn"))

@bot.callback_query_handler(func=lambda c: c.data.startswith(("buyfood_","buytoy_","buydecor_","buyfurn_")))
def buy_item(call):
    data = call.data

    if data.startswith("buyfood_"):
        item = data.replace("buyfood_", "")
        shop_dict = food_shop
        reply = "Еда куплена 😼"

    elif data.startswith("buytoy_"):
        item = data.replace("buytoy_", "")
        shop_dict = toy_shop
        reply = "Игрушка куплена 😼"

    elif data.startswith("buydecor_"):
        item = data.replace("buydecor_", "")
        shop_dict = decor_shop
        reply = decor_replies[item]

    else:
        item = data.replace("buyfurn_", "")
        shop_dict = furniture_shop
        reply = furniture_replies[item]

    price, value = shop_dict[item]
    u = get_user(call.message.chat.id)

    if u[1] < price:
        bot.answer_callback_query(call.id, "Лапок нет, а аппетит есть 😾")
        return

    cur.execute(
        "UPDATE users SET paws = paws - ? WHERE user_id=?",
        (price, call.message.chat.id)
    )

    add_item(call.message.chat.id, item)

    if shop_dict in [decor_shop, furniture_shop]:
        cur.execute(
            "UPDATE users SET comfort = CASE WHEN comfort + ? > 8 THEN 8 ELSE comfort + ? END WHERE user_id=?",
            (value, value, call.message.chat.id)
        )

    conn.commit()

    bot.answer_callback_query(call.id, "Куплено!")
    bot.send_message(call.message.chat.id, reply)

# =============== ИНВЕНТАРЬ ===============

@bot.message_handler(func=lambda m: m.text == "🎒 Инвентарь")
def inventory(msg):
    cur.execute(
        "SELECT item, amount FROM inventory WHERE user_id=? AND amount>0",
        (msg.chat.id,)
    )

    items = cur.fetchall()

    if not items:
        bot.send_message(msg.chat.id, "🎒 Пусто. Очень атмосферно 😼")
        return

    text = "🎒 Твой инвентарь\\n\\n"

    for item, amount in items:
        text += f"{item} × {amount}\\n"

    bot.send_message(msg.chat.id, text)

# =============== КОРМЛЕНИЕ ===============

@bot.callback_query_handler(func=lambda c: c.data == "feed_menu")
def feed_menu(call):
    cur.execute(
        "SELECT item, amount FROM inventory WHERE user_id=? AND amount>0",
        (call.message.chat.id,)
    )
    items = cur.fetchall()
    kb = types.InlineKeyboardMarkup()

    for item, amount in items:
        if item in food_shop:
            kb.add(types.InlineKeyboardButton(
                f"{item} × {amount}",
                callback_data=f"feed_{item}"
            ))

    if not kb.keyboard:
        bot.answer_callback_query(call.id, "Инвентарь выглядит как мой сегодняшний ужин 😾")
        return

    bot.send_message(call.message.chat.id, "🍽 Чем кормить котика?", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("feed_") and c.data != "feed_menu")
def feed_cat(call):
    item = call.data.replace("feed_", "")
    value = food_shop[item][1]

    cur.execute(
        "SELECT amount FROM inventory WHERE user_id=? AND item=?",
        (call.message.chat.id, item)
    )

    row = cur.fetchone()

    if not row or row[0] <= 0:
        bot.answer_callback_query(call.id, "Этого больше нет 😼")
        return

    cur.execute(
        "UPDATE inventory SET amount = amount - 1 WHERE user_id=? AND item=?",
        (call.message.chat.id, item)
    )

    cur.execute(
        "UPDATE users SET hunger = CASE WHEN hunger + ? > 8 THEN 8 ELSE hunger + ? END WHERE user_id=?",
        (value, value, call.message.chat.id)
    )

    conn.commit()

    reply = feed_replies.get(item, f"Котик съел {item} 😋")

    bot.answer_callback_query(call.id, "Ням 😋")
    bot.send_message(call.message.chat.id, reply)

# =============== ИГРЫ ===============

toy_replies = {
    "🪶 Перо": "Классика. Уважаю 🪶",
    "🧶 Клубок": "Я запутался. И мне это нравится 🧶",
    "🧸 Мягкая игрушка": "Теперь у меня есть добыча 😼",
    "🖱️ Игрушечная мышка": "Мышка поймана. Самооценка повышена 🐭",
    "⚽ Мячик": "Я гонял его по всей комнате ⚽😼",
    "🐭 Мышка с перьями": "Это уже серьёзный уровень охоты 😼",
    "🦋 Игрушка-бабочка": "Бабочка была слишком самоуверенной 🦋😼",
    "🪀 Интерактивная игрушка": "Ого. Ты реально тратишь на меня лапки 😳"
}

@bot.callback_query_handler(func=lambda c: c.data == "play_menu")
def play_menu(call):
    cur.execute(
        "SELECT item, amount FROM inventory WHERE user_id=? AND amount>0",
        (call.message.chat.id,)
    )

    items = cur.fetchall()
    kb = types.InlineKeyboardMarkup()

    for item, amount in items:
        if item in toy_shop:
            kb.add(types.InlineKeyboardButton(
                f"{item} × {amount}",
                callback_data=f"play_{item}"
            ))

    if not kb.keyboard:
        bot.answer_callback_query(call.id, "Игрушек нет. Скука официально подтверждена 😿")
        return

    bot.send_message(call.message.chat.id, "🎮 Во что играть?", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data.startswith("play_") and c.data != "play_menu")
def play_cat(call):
    item = call.data.replace("play_", "")
    value = toy_shop[item][1]

    cur.execute(
        "SELECT amount FROM inventory WHERE user_id=? AND item=?",
        (call.message.chat.id, item)
    )

    row = cur.fetchone()

    if not row or row[0] <= 0:
        bot.answer_callback_query(call.id, "Этого больше нет 😼")
        return

    cur.execute(
        "UPDATE inventory SET amount = amount - 1 WHERE user_id=? AND item=?",
        (call.message.chat.id, item)
    )

    cur.execute(
        "UPDATE users SET happiness = CASE WHEN happiness + ? > 8 THEN 8 ELSE happiness + ? END WHERE user_id=?",
        (value, value, call.message.chat.id)
    )

    conn.commit()

    reply = toy_replies.get(item, random.choice(play_replies))

    bot.answer_callback_query(call.id, "🎮")
    bot.send_message(call.message.chat.id, reply)
    # =============== КОТОКВЕСТ ===============

quest_replies = [
    "Сегодня у меня для тебя задание. Не спорь 😼",
    "Да-да, опять придётся быть человеком 😏",
    "Выполни это, и я сделаю вид, что впечатлён 😼",
    "Небольшой квест от самого важного кота 🐈‍⬛"
]

@bot.message_handler(func=lambda m: m.text == "🎲 Котоквест")
def quest(msg):
    q = random.choice(quests)
    reply = random.choice(quest_replies)

    text = f"""
🎲 ЕЖЕДНЕВНЫЙ КОТОКВЕСТ

{q}

🐾 Награда: +20 🐾

😼 {reply}
"""

    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("✅ Выполнил(а)", callback_data="quest_done"))

    bot.send_message(msg.chat.id, text, reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data == "quest_done")
def quest_done(call):
    add_paws(call.message.chat.id, 20)

    replies = [
        "Ладно, это было достойно 😼",
        "Котик одобрительно кивает 🐈‍⬛",
        "Вот за это держи лапки 🐾",
        "Ты начинаешь меня приятно удивлять 😏"
    ]

    bot.answer_callback_query(call.id, "+20 🐾")
    bot.send_message(call.message.chat.id, random.choice(replies))

# =============== ПРОЧЕЕ ===============

@bot.message_handler(func=lambda m: m.text == "⚙️ Прочее")
def other(msg):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🤍 Погладить котика", callback_data="pet_cat"))
    kb.add(types.InlineKeyboardButton("💔 Срыв", callback_data="fail"))
    kb.add(types.InlineKeyboardButton("🌱 Держусь", callback_data="hold"))
    kb.add(types.InlineKeyboardButton("🔄 Сбросить прогресс", callback_data="reset"))

    bot.send_message(msg.chat.id, "⚙️ Прочее", reply_markup=kb)

# =============== ПОГЛАДИТЬ ===============

pet_replies = [
    "Мур… Ладно, это было приятно 🥹",
    "Не привыкай, я всё ещё дерзкий 😼",
    "Разрешаю гладить ещё 3 секунды 😌",
    "Котик делает вид, что ему всё равно 😼",
    "*громкое мурчание, которое он пытается скрыть* 🐈‍⬛"
]

@bot.callback_query_handler(func=lambda c: c.data == "pet_cat")
def pet_cat(call):
    bot.answer_callback_query(call.id, "Мур 🐈‍⬛")
    bot.send_message(call.message.chat.id, random.choice(pet_replies))

# =============== СРЫВ ===============

fail_replies = [
    "Эй. Один срыв — не конец игры 💗",
    "Я всё ещё здесь. Просто попробуем снова 🌱",
    "Минус жизнь, но не минус ты 🐈‍⬛",
    "Даже самые упрямые котики иногда ошибаются 💗"
]

@bot.callback_query_handler(func=lambda c: c.data == "fail")
def fail(call):
    cur.execute(
        "UPDATE users SET lives = CASE WHEN lives > 0 THEN lives - 1 ELSE 0 END WHERE user_id=?",
        (call.message.chat.id,)
    )
    conn.commit()

    u = get_user(call.message.chat.id)

    bot.answer_callback_query(call.id, "-1 ❤️")

    if u[2] == 0:
        bot.send_message(
            call.message.chat.id,
            "💔 Котик ушёл…\\n\\nНо ты всегда можешь начать сначала 🌱"
        )
    else:
        bot.send_message(call.message.chat.id, random.choice(fail_replies))

# =============== ДЕРЖУСЬ ===============

hold_replies = [
    "Вот это уже звучит серьёзно 😼",
    "Котик уважительно кивает 🐈‍⬛",
    "Продолжаем двигаться дальше 🌱",
    "Я верю в тебя. Но не говори никому 😳"
]

@bot.callback_query_handler(func=lambda c: c.data == "hold")
def hold(call):
    cur.execute(
        "UPDATE users SET lives = CASE WHEN lives < 3 THEN lives + 1 ELSE 3 END WHERE user_id=?",
        (call.message.chat.id,)
    )
    conn.commit()

    bot.answer_callback_query(call.id, "+1 ❤️")
    bot.send_message(call.message.chat.id, random.choice(hold_replies))

# =============== СБРОС ===============

@bot.callback_query_handler(func=lambda c: c.data == "reset")
def reset_confirm(call):
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton("✅ Да, сбросить", callback_data="reset_yes"),
        types.InlineKeyboardButton("❌ Отмена", callback_data="reset_no")
    )

    bot.send_message(
        call.message.chat.id,
        "⚠️ Ты уверена?\\nВсе лапки, вещи и прогресс будут удалены.",
        reply_markup=kb
    )


@bot.callback_query_handler(func=lambda c: c.data == "reset_no")
def reset_no(call):
    bot.answer_callback_query(call.id, "Фух. Котик спасён 😼")


@bot.callback_query_handler(func=lambda c: c.data == "reset_yes")
def reset_yes(call):
    uid = call.message.chat.id

    cur.execute("DELETE FROM users WHERE user_id=?", (uid,))
    cur.execute("DELETE FROM inventory WHERE user_id=?", (uid,))
    cur.execute("DELETE FROM daily_tasks WHERE user_id=?", (uid,))
    conn.commit()

    bot.answer_callback_query(call.id, "Сброшено")

    bot.send_message(
        uid,
        "🔄 Начинаем заново. Я сделаю вид, что ничего не видел 😼"
    )

    start(call.message)

# =============== НЕИЗВЕСТНОЕ СООБЩЕНИЕ ===============

@bot.message_handler(func=lambda m: True)
def unknown(msg):
    replies = [
        "Мяу? Я не понял 😼",
        "Нажми кнопку, человек 👀",
        "Я кот, а не телепат 🐈‍⬛",
        "Сложные слова. Попробуй кнопки 😏"
    ]

    bot.send_message(msg.chat.id, random.choice(replies), reply_markup=main_menu())

# =============== ЗАПУСК ===============

print("🐈‍⬛ Котик запущен!")

while True:
    try:
        bot.infinity_polling(timeout=30, long_polling_timeout=30)
    except Exception as e:
        print("Ошибка:", e)
        time.sleep(5)
        
