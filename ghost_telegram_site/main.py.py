#!/usr/bin/env python3
import logging
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters
from bot.handlers import *
from config import config

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    """Запуск бота"""
    # Создаём приложение
    application = Application.builder().token(config.BOT_TOKEN).build()
    
    # Обработчики команд
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("balance", balance_command))
    application.add_handler(CommandHandler("id", id_command))
    application.add_handler(CommandHandler("shop", shop_command))
    application.add_handler(CommandHandler("auction", auction_command))
    application.add_handler(CommandHandler("nft", nft_command))
    application.add_handler(CommandHandler("gift", gift_command))
    application.add_handler(CommandHandler("stars", stars_command))
    application.add_handler(CommandHandler("collection", collection_command))
    application.add_handler(CommandHandler("admin", admin_command))
    
    # Обработчики кнопок
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Обработчики сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    
    # Запуск бота
    print("🤖 Ghost Telegram Bot запущен...")
    print("📱 Используйте /start для начала")
    application.run_polling(allowed_updates=["message", "callback_query"])

if __name__ == "__main__":
    # Инициализация базы данных
    from database import init_db
    init_db()
    
    # Запуск бота
    main()