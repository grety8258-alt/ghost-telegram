import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram Bot
    BOT_TOKEN = os.getenv("BOT_TOKEN", "ВАШ_ТОКЕН_БОТА")
    ADMIN_IDS = [852698387]  # Ваш ID
    
    # Database
    DATABASE_URL = "sqlite:///ghost_telegram.db"
    
    # Web App URL
    WEBAPP_URL = "https://ваш-сайт.vercel.app"
    
    # Крипто
    ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", "секретный_ключ_шифрования")
    
    # Коллекционные номера
    SPECIAL_NUMBERS = {
        888: {"name": "Lucky 888", "price": 8888, "rarity": "legendary"},
        777: {"name": "Lucky 777", "price": 7777, "rarity": "epic"},
        999: {"name": "Ultimate 999", "price": 9999, "rarity": "legendary"},
        1000: {"name": "First Edition", "price": 10000, "rarity": "legendary"},
        666: {"name": "Devil's Number", "price": 6666, "rarity": "rare"},
        123: {"name": "Starter", "price": 1234, "rarity": "common"}
    }
    
    # Цены подарков
    GIFT_PRICES = {
        "balloon": 10,      # 🎈
        "cake": 50,         # 🎂
        "crown": 100,       # 👑
        "rocket": 75,       # 🚀
        "diamond": 200,     # 💎
        "pepe_plush": 500,  # 🐸
    }
    
    # Награды
    BONUSES = {
        "daily_login": 10,
        "invite_friend": 100,
        "first_nft": 500,
        "special_number": 1000
    }

config = Config()