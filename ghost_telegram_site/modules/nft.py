import random
from datetime import datetime
from database import Session, NFT, User
from config import config

class NFTSystem:
    def __init__(self):
        self.session = Session()
    
    def create_nft(self, user_id, name, description, price=50):
        """Создание нового NFT"""
        user = self.session.query(User).filter_by(id=user_id).first()
        
        if not user:
            return None, "Пользователь не найден"
        
        # Проверяем баланс
        if user.balance < price:
            return None, "Недостаточно звёзд"
        
        # Списываем звёзды
        user.balance -= price
        
        # Генерируем коллекционный номер
        collection_number = self._generate_collection_number()
        
        # Определяем редкость
        rarity = self._determine_rarity(collection_number)
        
        # Создаём NFT
        nft = NFT(
            nft_id=f"NFT_{collection_number}_{int(datetime.now().timestamp())}",
            name=name,
            description=description,
            collection_number=collection_number,
            rarity=rarity,
            owner_id=user_id,
            mint_price=price,
            metadata={
                "created_by": user.telegram_id,
                "special_number": collection_number in config.SPECIAL_NUMBERS
            }
        )
        
        self.session.add(nft)
        self.session.commit()
        
        return nft, None
    
    def _generate_collection_number(self):
        """Генерация коллекционного номера"""
        # Проверяем существующие номера
        existing_numbers = [n[0] for n in self.session.query(NFT.collection_number).all()]
        
        # Пытаемся сгенерировать специальный номер с шансом 0.1%
        if random.random() < 0.001:
            special_numbers = list(config.SPECIAL_NUMBERS.keys())
            available_special = [n for n in special_numbers if n not in existing_numbers]
            if available_special:
                return random.choice(available_special)
        
        # Генерируем обычный номер
        while True:
            number = random.randint(1000, 9999)
            if number not in existing_numbers:
                return number
    
    def _determine_rarity(self, number):
        """Определение редкости по номеру"""
        if number in config.SPECIAL_NUMBERS:
            return config.SPECIAL_NUMBERS[number]["rarity"]
        
        if number % 100 == 0:
            return "epic"
        elif number % 10 == 0:
            return "rare"
        else:
            return "common"
    
    def get_user_nfts(self, user_id):
        """Получение NFT пользователя"""
        return self.session.query(NFT).filter_by(owner_id=user_id).all()
    
    def get_nft_by_number(self, number):
        """Поиск NFT по номеру"""
        return self.session.query(NFT).filter_by(collection_number=number).first()
    
    def transfer_nft(self, nft_id, from_user_id, to_user_id):
        """Передача NFT другому пользователю"""
        nft = self.session.query(NFT).filter_by(
            nft_id=nft_id,
            owner_id=from_user_id
        ).first()
        
        if not nft:
            return False, "NFT не найден"
        
        nft.owner_id = to_user_id
        self.session.commit()
        
        return True, "NFT передан"