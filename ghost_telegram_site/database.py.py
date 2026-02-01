from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, JSON, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import json

Base = declarative_base()
engine = create_engine("sqlite:///ghost_telegram.db")
Session = sessionmaker(bind=engine)

# Модели данных
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    first_name = Column(String(100))
    last_name = Column(String(100))
    phone = Column(String(20))
    balance = Column(Float, default=0.0)  # Звёзды
    created_at = Column(DateTime, default=datetime.now)
    last_seen = Column(DateTime, default=datetime.now)
    
    # Связи
    nfts = relationship("NFT", back_populates="owner")
    gifts = relationship("Gift", back_populates="owner")
    bids = relationship("Bid", back_populates="user")
    auctions = relationship("Auction", back_populates="creator")

class NFT(Base):
    __tablename__ = 'nfts'
    
    id = Column(Integer, primary_key=True)
    nft_id = Column(String(50), unique=True)  # Уникальный ID NFT
    name = Column(String(100))
    description = Column(Text)
    image_url = Column(String(500))
    collection_number = Column(Integer, unique=True)  # Коллекционный номер
    rarity = Column(String(20))  # common, rare, epic, legendary
    metadata = Column(JSON)  # Дополнительные данные
    
    # Владелец
    owner_id = Column(Integer, ForeignKey('users.id'))
    owner = relationship("User", back_populates="nfts")
    
    # Цена создания
    mint_price = Column(Float)
    created_at = Column(DateTime, default=datetime.now)
    
    # Для аукциона
    on_auction = Column(Boolean, default=False)
    auction_id = Column(Integer, ForeignKey('auctions.id'), nullable=True)
    
    def is_special_number(self):
        """Проверяет, является ли номер специальным"""
        special_numbers = [888, 777, 999, 1000, 666]
        return self.collection_number in special_numbers
    
    def get_special_info(self):
        """Информация о специальном номере"""
        from config import config
        if self.collection_number in config.SPECIAL_NUMBERS:
            return config.SPECIAL_NUMBERS[self.collection_number]
        return None

class Auction(Base):
    __tablename__ = 'auctions'
    
    id = Column(Integer, primary_key=True)
    auction_id = Column(String(50), unique=True)  # Публичный ID аукциона
    nft_id = Column(Integer, ForeignKey('nfts.id'))
    start_price = Column(Float)
    current_price = Column(Float)
    start_time = Column(DateTime, default=datetime.now)
    end_time = Column(DateTime)
    status = Column(String(20))  # active, ended, cancelled, sold
    
    # Создатель
    creator_id = Column(Integer, ForeignKey('users.id'))
    creator = relationship("User", back_populates="auctions")
    
    # Победитель
    winner_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    winner = relationship("User", foreign_keys=[winner_id])
    
    # Ставки
    bids = relationship("Bid", back_populates="auction")
    
    # NFT
    nft = relationship("NFT", backref="auction_ref")

class Bid(Base):
    __tablename__ = 'bids'
    
    id = Column(Integer, primary_key=True)
    auction_id = Column(Integer, ForeignKey('auctions.id'))
    user_id = Column(Integer, ForeignKey('users.id'))
    amount = Column(Float)
    timestamp = Column(DateTime, default=datetime.now)
    is_winner = Column(Boolean, default=False)
    
    # Связи
    auction = relationship("Auction", back_populates="bids")
    user = relationship("User", back_populates="bids")

class Gift(Base):
    __tablename__ = 'gifts'
    
    id = Column(Integer, primary_key=True)
    gift_id = Column(String(50))
    name = Column(String(100))
    emoji = Column(String(10))
    price = Column(Float)
    category = Column(String(50))
    animated = Column(Boolean, default=False)
    limited = Column(Boolean, default=False)
    
    # Владелец
    owner_id = Column(Integer, ForeignKey('users.id'))
    owner = relationship("User", back_populates="gifts")
    
    # Отправитель
    sender_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    sender = relationship("User", foreign_keys=[sender_id])
    
    sent_at = Column(DateTime, default=datetime.now)
    message = Column(Text, nullable=True)

class Transaction(Base):
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    amount = Column(Float)
    type = Column(String(50))  # deposit, withdraw, purchase, gift, bonus
    description = Column(Text)
    timestamp = Column(DateTime, default=datetime.now)
    status = Column(String(20), default="completed")  # pending, completed, failed

# Создание таблиц
def init_db():
    Base.metadata.create_all(engine)
    print("✅ База данных инициализирована")

if __name__ == "__main__":
    init_db()