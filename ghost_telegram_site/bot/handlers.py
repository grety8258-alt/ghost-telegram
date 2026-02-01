from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import ContextTypes
import json
from datetime import datetime, timedelta
from database import Session, User, NFT, Auction, Gift, Transaction
from modules.auction import AuctionSystem
from modules.nft import NFTSystem
from modules.gifts import GiftSystem
from modules.stars import StarsSystem
from modules.collection import CollectionSystem
from config import config

# Инициализация систем
auction_system = AuctionSystem()
nft_system = NFTSystem()
gift_system = GiftSystem()
stars_system = StarsSystem()
collection_system = CollectionSystem()

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    user = update.effective_user
    chat_id = update.effective_chat.id
    
    # Регистрация пользователя
    session = Session()
    db_user = session.query(User).filter_by(telegram_id=user.id).first()
    
    if not db_user:
        db_user = User(
            telegram_id=user.id,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
            balance=100.0  # Бонус за регистрацию
        )
        session.add(db_user)
        session.commit()
        
        # Бонусная транзакция
        transaction = Transaction(
            user_id=db_user.id,
            amount=100.0,
            type="bonus",
            description="Бонус за регистрацию"
        )
        session.add(transaction)
        session.commit()
    
    # Создаём клавиатуру с кнопками
    keyboard = [
        [InlineKeyboardButton("📱 Открыть Ghost Telegram", web_app=WebAppInfo(url=config.WEBAPP_URL))],
        [
            InlineKeyboardButton("💰 Баланс", callback_data="balance"),
            InlineKeyboardButton("🎁 Подарки", callback_data="gifts")
        ],
        [
            InlineKeyboardButton("🎪 Аукцион", callback_data="auction"),
            InlineKeyboardButton("🖼 NFT", callback_data="nft")
        ],
        [
            InlineKeyboardButton("⭐ Звёзды", callback_data="stars"),
            InlineKeyboardButton("🔢 Коллекция", callback_data="collection")
        ],
        [InlineKeyboardButton("🆘 Помощь", callback_data="help")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = f"""
👻 *Добро пожаловать в Ghost Telegram, {user.first_name}!*

🎯 *Ваши возможности:*
• 💰 *Баланс:* {db_user.balance} ⭐
• 🎁 *Подарки:* отправляйте друзьям
• 🎪 *NFT Аукцион:* покупайте уникальные номера
• 🖼 *Коллекция:* собирайте специальные номера
• 🔢 *+888:* удачный номер для везения

📱 *Нажмите кнопку ниже, чтобы открыть полное приложение!*

🆔 *Ваш ID:* `{db_user.telegram_id}`
💎 *Бонус:* +100 ⭐ за регистрацию
"""
    
    await update.message.reply_text(
        welcome_text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    
    session.close()

async def balance_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /balance"""
    user = update.effective_user
    session = Session()
    db_user = session.query(User).filter_by(telegram_id=user.id).first()
    
    if not db_user:
        await update.message.reply_text("Вы не зарегистрированы. Используйте /start")
        return
    
    # Получаем последние транзакции
    transactions = session.query(Transaction).filter_by(user_id=db_user.id)\
        .order_by(Transaction.timestamp.desc()).limit(5).all()
    
    transaction_text = "\n".join([
        f"• {t.timestamp.strftime('%d.%m %H:%M')}: {t.type} - {t.amount} ⭐"
        for t in transactions
    ])
    
    balance_text = f"""
💰 *Ваш баланс*

⭐ *Звёзды:* `{db_user.balance}`

💸 *Последние операции:*
{transaction_text if transactions else "• Нет операций"}

🎁 *Что можно купить:*
• Воздушный шар - 10 ⭐
• Торт - 50 ⭐
• Корона - 100 ⭐
• Pepe Plush NFT - 500 ⭐

💳 *Пополнить баланс:*
1. Переведите звёзды на @ghost_stars_bot
2. Или нажмите кнопку ниже
"""
    
    keyboard = [
        [InlineKeyboardButton("🔄 Обновить", callback_data="refresh_balance")],
        [InlineKeyboardButton("💰 Пополнить", callback_data="add_stars")],
        [InlineKeyboardButton("📤 Вывести", callback_data="withdraw_stars")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        balance_text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    
    session.close()

async def auction_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /auction - NFT аукцион"""
    session = Session()
    
    # Получаем активные аукционы
    active_auctions = session.query(Auction).filter(
        Auction.status == "active",
        Auction.end_time > datetime.now()
    ).all()
    
    if not active_auctions:
        await update.message.reply_text("🎪 *Аукцион NFT*\n\nНа данный момент нет активных аукционов.")
        return
    
    auction_text = "🎪 *Активные аукционы NFT*\n\n"
    
    for auction in active_auctions[:5]:  # Показываем первые 5
        time_left = auction.end_time - datetime.now()
        hours = time_left.seconds // 3600
        minutes = (time_left.seconds % 3600) // 60
        
        # Получаем NFT
        nft = session.query(NFT).filter_by(id=auction.nft_id).first()
        
        # Проверяем специальный номер
        special_info = ""
        if nft and nft.collection_number == 888:
            special_info = " 🍀 *LUCKY 888*"
        elif nft and nft.collection_number in [777, 999]:
            special_info = " ⭐ *SPECIAL*"
        
        auction_text += f"""
🔢 *#{nft.collection_number if nft else '???'}*{special_info}
📛 *{nft.name if nft else 'Неизвестно'}*
💰 *Текущая цена:* {auction.current_price} ⭐
⏰ *До конца:* {hours}ч {minutes}м
🏷️ *Стартовая:* {auction.start_price} ⭐
🆔 `/bid_{auction.auction_id}`

"""
    
    auction_text += "\n💡 *Используйте* `/bid_XXX сумма` *для ставки*"
    
    keyboard = [
        [InlineKeyboardButton("📊 Мои ставки", callback_data="my_bids")],
        [InlineKeyboardButton("➕ Создать аукцион", callback_data="create_auction")],
        [InlineKeyboardButton("🔢 Искать номер 888", callback_data="find_888")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        auction_text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    
    session.close()

async def nft_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /nft - Мои NFT"""
    user = update.effective_user
    session = Session()
    
    db_user = session.query(User).filter_by(telegram_id=user.id).first()
    
    if not db_user:
        await update.message.reply_text("Вы не зарегистрированы. Используйте /start")
        return
    
    # Получаем NFT пользователя
    user_nfts = session.query(NFT).filter_by(owner_id=db_user.id).all()
    
    if not user_nfts:
        await update.message.reply_text("🖼 *Ваши NFT*\n\nУ вас пока нет NFT. Приобретите на аукционе!")
        return
    
    nft_text = f"🖼 *Ваша коллекция NFT* ({len(user_nfts)})\n\n"
    
    for nft in user_nfts[:10]:  # Показываем первые 10
        # Проверяем специальный номер
        if nft.collection_number == 888:
            emoji = "🍀"
            special = " *LUCKY 888*"
        elif nft.collection_number == 777:
            emoji = "🎰"
            special = " *LUCKY 777*"
        elif nft.collection_number == 999:
            emoji = "👑"
            special = " *ULTIMATE 999*"
        else:
            emoji = "🖼"
            special = ""
        
        nft_text += f"""
{emoji} *#{nft.collection_number:04d}*{special}
📛 *{nft.name}*
📝 {nft.description[:50]}...
🎨 *Редкость:* {nft.rarity.upper()}
📅 {nft.created_at.strftime('%d.%m.%Y')}

"""
    
    if len(user_nfts) > 10:
        nft_text += f"\n... и ещё {len(user_nfts) - 10} NFT"
    
    keyboard = [
        [InlineKeyboardButton("➕ Создать NFT", callback_data="create_nft")],
        [InlineKeyboardButton("🎪 Выставить на аукцион", callback_data="sell_nft")],
        [InlineKeyboardButton("🔢 Найти номер 888", callback_data="hunt_888")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        nft_text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    
    session.close()

async def gift_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /gift - Магазин подарков"""
    keyboard = [
        [InlineKeyboardButton("🎈 Воздушный шар - 10 ⭐", callback_data="gift_balloon")],
        [InlineKeyboardButton("🎂 Торт - 50 ⭐", callback_data="gift_cake")],
        [InlineKeyboardButton("👑 Корона - 100 ⭐", callback_data="gift_crown")],
        [InlineKeyboardButton("🚀 Ракета - 75 ⭐", callback_data="gift_rocket")],
        [InlineKeyboardButton("💎 Алмаз - 200 ⭐", callback_data="gift_diamond")],
        [InlineKeyboardButton("🐸 Pepe Plush - 500 ⭐", callback_data="gift_pepe")],
        [InlineKeyboardButton("🎁 Мои подарки", callback_data="my_gifts")],
        [InlineKeyboardButton("💝 Отправить подарок", callback_data="send_gift")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    gift_text = """
🎁 *Магазин подарков*

Выберите подарок для отправки другу:

🎈 *Воздушный шар* - 10 ⭐
Простой и милый подарок

🎂 *Торт* - 50 ⭐
Поздравьте с днём рождения!

👑 *Корона* - 100 ⭐
Для короля/королевы чата

🚀 *Ракета* - 75 ⭐
К звёздам!

💎 *Алмаз* - 200 ⭐
Роскошный подарок

🐸 *Pepe Plush* - 500 ⭐
Коллекционный NFT подарок

💡 *Подарки сохраняются у получателя навсегда!*
"""
    
    await update.message.reply_text(
        gift_text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )

async def stars_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /stars - Управление звёздами"""
    user = update.effective_user
    session = Session()
    
    db_user = session.query(User).filter_by(telegram_id=user.id).first()
    
    if not db_user:
        await update.message.reply_text("Вы не зарегистрированы. Используйте /start")
        return
    
    stars_text = f"""
⭐ *Telegram Stars*

💰 *Ваш баланс:* `{db_user.balance}` ⭐

💎 *Звёзды* - это внутренняя валюта Ghost Telegram:

🎁 *Покупка подарков*
🎪 *Ставки на аукционах*
🖼 *Создание NFT*
🔢 *Покупка специальных номеров*

💸 *Способы получения:*
1. 🎁 Бонус за регистрацию
2. 📅 Ежедневный вход
3. 👥 Приглашение друзей
4. 🎪 Продажа NFT на аукционе
5. 💳 Пополнение баланса

📊 *Курс:* 1 ⭐ ≈ 1 ₽
"""
    
    keyboard = [
        [InlineKeyboardButton("💰 Пополнить баланс", callback_data="deposit_stars")],
        [InlineKeyboardButton("📤 Вывести звёзды", callback_data="withdraw_stars")],
        [InlineKeyboardButton("🎁 Получить бонус", callback_data="daily_bonus")],
        [InlineKeyboardButton("👥 Пригласить друга", callback_data="invite_friend")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        stars_text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    
    session.close()

async def collection_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /collection - Коллекционные номера"""
    collection_text = """
🔢 *Коллекционные номера*

Каждый NFT имеет уникальный коллекционный номер.
Некоторые номера считаются *особенными* и приносят удачу!

🍀 *СПЕЦИАЛЬНЫЕ НОМЕРА:*

*#888 - LUCKY 888* 🍀
Самый удачный номер в азиатской культуре
Цена: 8888 ⭐
Редкость: LEGENDARY

*#777 - LUCKY 777* 🎰
Номер для выигрышей и азартных игр
Цена: 7777 ⭐
Редкость: EPIC

*#999 - ULTIMATE 999* 👑
Максимальный номер, символ совершенства
Цена: 9999 ⭐
Редкость: LEGENDARY

*#1000 - FIRST EDITION* 🎉
Первый NFT в коллекции
Цена: 10000 ⭐
Редкость: LEGENDARY

*#666 - DEVIL'S NUMBER* 😈
Загадочный и мистический номер
Цена: 6666 ⭐
Редкость: RARE

💡 *Особенности специальных номеров:*
• Нельзя создать, только купить на аукционе
• Цена постоянно растёт
• Приносят удачу владельцу
• Статусный предмет
"""
    
    keyboard = [
        [InlineKeyboardButton("🍀 Найти номер 888", callback_data="find_888")],
        [InlineKeyboardButton("🎰 Найти номер 777", callback_data="find_777")],
        [InlineKeyboardButton("👑 Найти номер 999", callback_data="find_999")],
        [InlineKeyboardButton("📊 Топ коллекционеров", callback_data="top_collectors")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        collection_text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатий кнопок"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data == "balance":
        await balance_command(query, context)
    elif data == "gifts":
        await gift_command(query, context)
    elif data == "auction":
        await auction_command(query, context)
    elif data == "nft":
        await nft_command(query, context)
    elif data == "stars":
        await stars_command(query, context)
    elif data == "collection":
        await collection_command(query, context)
    elif data == "help":
        await help_command(query, context)
    
    # Обработка подарков
    elif data.startswith("gift_"):
        gift_type = data.split("_")[1]
        await handle_gift_purchase(query, context, gift_type)
    
    # Обработка NFT
    elif data == "create_nft":
        await create_nft_dialog(query, context)
    elif data == "find_888":
        await find_special_number(query, context, 888)
    elif data == "find_777":
        await find_special_number(query, context, 777)
    elif data == "find_999":
        await find_special_number(query, context, 999)
    
    # Обработка звёзд
    elif data == "deposit_stars":
        await deposit_stars_dialog(query, context)
    elif data == "daily_bonus":
        await give_daily_bonus(query, context)
    
    # Обработка аукциона
    elif data == "create_auction":
        await create_auction_dialog(query, context)
    elif data == "my_bids":
        await show_my_bids(query, context)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /help"""
    help_text = """
🤖 *Ghost Telegram - Помощь*

🎯 *Основные команды:*
/start - Запустить бота
/balance - Проверить баланс звёзд
/auction - NFT аукцион
/nft - Мои NFT
/gift - Магазин подарков
/stars - Управление звёздами
/collection - Коллекционные номера
/id - Мой ID

🎪 *Аукцион NFT:*
• Покупайте и продавайте NFT
• Специальные номера (888, 777, 999)
• Делайте ставки
• Следите за временем

🎁 *Подарки:*
• Отправляйте друзьям
• Хранятся навсегда
• Разные категории
• Коллекционные NFT подарки

⭐ *Звёзды:*
• Внутренняя валюта
• Покупка подарков и NFT
• Пополнение через бота
• Бонусы за активность

🔢 *Коллекционные номера:*
• #888 - Lucky 888 (🍀)
• #777 - Lucky 777 (🎰)
• #999 - Ultimate 999 (👑)
• #1000 - First Edition (🎉)

📱 *Полная версия:*
Нажмите кнопку "Открыть Ghost Telegram"
для доступа ко всем функциям!

🆘 *Поддержка:* @ghost_support_bot
"""
    
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений"""
    text = update.message.text
    
    # Обработка ставок на аукцион
    if text.startswith("/bid_"):
        await handle_bid_command(update, context)
    
    # Обработка создания NFT
    elif text.startswith("/create_nft"):
        await handle_create_nft(update, context)
    
    # Обработка пополнения баланса
    elif text.startswith("/deposit"):
        await handle_deposit(update, context)
    
    else:
        await update.message.reply_text(
            "Используйте команды или кнопки меню. /help - помощь",
            parse_mode='Markdown'
        )

# Дополнительные функции обработки
async def handle_gift_purchase(query, context, gift_type):
    """Покупка подарка"""
    user = query.from_user
    session = Session()
    
    db_user = session.query(User).filter_by(telegram_id=user.id).first()
    
    if not db_user:
        await query.edit_message_text("Вы не зарегистрированы. Используйте /start")
        return
    
    gift_prices = {
        "balloon": 10,
        "cake": 50,
        "crown": 100,
        "rocket": 75,
        "diamond": 200,
        "pepe": 500
    }
    
    price = gift_prices.get(gift_type, 0)
    gift_names = {
        "balloon": "🎈 Воздушный шар",
        "cake": "🎂 Торт",
        "crown": "👑 Корона",
        "rocket": "🚀 Ракета",
        "diamond": "💎 Алмаз",
        "pepe": "🐸 Pepe Plush NFT"
    }
    
    gift_name = gift_names.get(gift_type, "Подарок")
    
    if db_user.balance < price:
        await query.edit_message_text(
            f"❌ Недостаточно звёзд!\n\n{gift_name} стоит {price} ⭐\nУ вас: {db_user.balance} ⭐\n\nПополните баланс /stars",
            parse_mode='Markdown'
        )
        return
    
    # Списываем звёзды
    db_user.balance -= price
    session.commit()
    
    # Создаём подарок
    gift = Gift(
        gift_id=f"gift_{datetime.now().timestamp()}",
        name=gift_name,
        emoji=gift_name[0],
        price=price,
        category=gift_type,
        owner_id=db_user.id
    )
    session.add(gift)
    session.commit()
    
    await query.edit_message_text(
        f"✅ Подарок приобретён!\n\n{gift_name}\nСтоимость: {price} ⭐\n\nИспользуйте /gift чтобы отправить другу",
        parse_mode='Markdown'
    )
    
    session.close()

async def find_special_number(query, context, number):
    """Поиск специального номера"""
    session = Session()
    
    # Ищем NFT с таким номером
    nft = session.query(NFT).filter_by(collection_number=number).first()
    
    if nft:
        # Проверяем владельца
        owner = session.query(User).filter_by(id=nft.owner_id).first()
        
        special_names = {
            888: "🍀 LUCKY 888",
            777: "🎰 LUCKY 777",
            999: "👑 ULTIMATE 999"
        }
        
        special_text = f"""
{special_names.get(number, f"#{number}")}

👤 *Владелец:* {owner.first_name if owner else "Неизвестно"}
📅 *Создан:* {nft.created_at.strftime('%d.%m.%Y')}
🎨 *Редкость:* {nft.rarity.upper()}

💎 *Этот номер уже существует в коллекции!*
"""
        
        # Проверяем на аукционе ли
        if nft.on_auction:
            auction = session.query(Auction).filter_by(nft_id=nft.id).first()
            if auction:
                special_text += f"\n💰 *На аукционе за:* {auction.current_price} ⭐"
                special_text += f"\n🆔 `/bid_{auction.auction_id}`"
    
    else:
        special_text = f"""
🔢 *#{number}*

🆕 *Этот номер ещё свободен!*

💡 *Как получить:*
1. Создайте NFT
2. Если повезёт, получите этот номер
3. Или купите на аукционе

🎲 *Шанс получить:* 0.1%
💰 *Примерная стоимость:* {number * 10} ⭐
"""
    
    await query.edit_message_text(special_text, parse_mode='Markdown')
    session.close()

async def create_nft_dialog(query, context):
    """Диалог создания NFT"""
    await query.edit_message_text(
        "🖼 *Создание NFT*\n\n"
        "Отправьте команду:\n"
        "`/create_nft Название|Описание|Цена`\n\n"
        "*Пример:*\n"
        "`/create_nft Мой первый NFT|Это мой первый NFT|100`\n\n"
        "💎 *Стоимость создания:* 50 ⭐\n"
        "🔢 *Номер присваивается случайно*\n"
        "🍀 *Шанс получить 888:* 0.1%",
        parse_mode='Markdown'
    )

async def deposit_stars_dialog(query, context):
    """Диалог пополнения баланса"""
    await query.edit_message_text(
        "💰 *Пополнение баланса*\n\n"
        "Отправьте команду:\n"
        "`/deposit количество`\n\n"
        "*Пример:*\n"
        "`/deposit 1000` - пополнить на 1000 ⭐\n\n"
        "💡 *В тестовом режиме:*\n"
        "Баланс пополняется автоматически\n\n"
        "📞 *Для реального пополнения:*\n"
        "Обратитесь к @admin",
        parse_mode='Markdown'
    )

async def give_daily_bonus(query, context):
    """Выдача ежедневного бонуса"""
    user = query.from_user
    session = Session()
    
    db_user = session.query(User).filter_by(telegram_id=user.id).first()
    
    if not db_user:
        await query.edit_message_text("Вы не зарегистрированы. Используйте /start")
        return
    
    # Проверяем, получал ли сегодня бонус
    today = datetime.now().date()
    last_bonus = session.query(Transaction).filter(
        Transaction.user_id == db_user.id,
        Transaction.type == "daily_bonus",
        Transaction.timestamp >= datetime.combine(today, datetime.min.time())
    ).first()
    
    if last_bonus:
        await query.edit_message_text(
            "🎁 *Ежедневный бонус*\n\n"
            "Вы уже получали бонус сегодня!\n"
            "Возвращайтесь завтра.",
            parse_mode='Markdown'
        )
        return
    
    # Выдаём бонус
    bonus_amount = 10  # 10 звёзд
    db_user.balance += bonus_amount
    
    transaction = Transaction(
        user_id=db_user.id,
        amount=bonus_amount,
        type="daily_bonus",
        description="Ежедневный бонус"
    )
    session.add(transaction)
    session.commit()
    
    await query.edit_message_text(
        f"🎉 *Бонус получен!*\n\n"
        f"+{bonus_amount} ⭐ добавлено на ваш баланс\n"
        f"💰 Теперь у вас: {db_user.balance} ⭐\n\n"
        f"💡 Заходите каждый день за бонусом!",
        parse_mode='Markdown'
    )
    
    session.close()

# Добавь остальные функции обработки по аналогии...

if __name__ == "__main__":
    print("✅ Handlers загружены")