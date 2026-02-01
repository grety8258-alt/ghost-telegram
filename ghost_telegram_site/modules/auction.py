from datetime import datetime, timedelta
import random
import string
from database import Session, Auction, NFT, Bid, User

class AuctionSystem:
    def __init__(self):
        self.session = Session()
    
    def create_auction(self, nft_id, start_price, duration_hours=24):
        """Создание нового аукциона"""
        # Генерируем ID аукциона
        auction_id = f"AUCTION_{''.join(random.choices(string.ascii_uppercase + string.digits, k=8))}"
        
        # Создаём аукцион
        auction = Auction(
            auction_id=auction_id,
            nft_id=nft_id,
            start_price=start_price,
            current_price=start_price,
            start_time=datetime.now(),
            end_time=datetime.now() + timedelta(hours=duration_hours),
            status="active"
        )
        
        self.session.add(auction)
        self.session.commit()
        
        # Помечаем NFT как на аукционе
        nft = self.session.query(NFT).filter_by(id=nft_id).first()
        if nft:
            nft.on_auction = True
            nft.auction_id = auction.id
            self.session.commit()
        
        return auction_id
    
    def place_bid(self, auction_id, user_id, amount):
        """Размещение ставки"""
        auction = self.session.query(Auction).filter_by(auction_id=auction_id).first()
        
        if not auction or auction.status != "active":
            return False, "Аукцион не активен"
        
        if datetime.now() > auction.end_time:
            auction.status = "ended"
            self.session.commit()
            return False, "Аукцион завершён"
        
        if amount <= auction.current_price:
            return False, "Ставка должна быть выше текущей"
        
        # Проверяем баланс пользователя
        user = self.session.query(User).filter_by(id=user_id).first()
        if not user or user.balance < amount:
            return False, "Недостаточно звёзд"
        
        # Создаём ставку
        bid = Bid(
            auction_id=auction.id,
            user_id=user_id,
            amount=amount
        )
        self.session.add(bid)
        
        # Обновляем текущую цену
        auction.current_price = amount
        self.session.commit()
        
        return True, "Ставка размещена"
    
    def end_auction(self, auction_id):
        """Завершение аукциона"""
        auction = self.session.query(Auction).filter_by(auction_id=auction_id).first()
        
        if not auction or auction.status != "active":
            return None
        
        if datetime.now() < auction.end_time:
            return None  # Аукцион ещё не завершился
        
        # Находим победителя (самую высокую ставку)
        winning_bid = self.session.query(Bid).filter_by(
            auction_id=auction.id
        ).order_by(Bid.amount.desc()).first()
        
        if winning_bid:
            # Обновляем статус аукциона
            auction.status = "sold"
            auction.winner_id = winning_bid.user_id
            
            # Помечаем ставку как победившую
            winning_bid.is_winner = True
            
            # Передаём NFT победителю
            nft = self.session.query(NFT).filter_by(id=auction.nft_id).first()
            if nft:
                nft.owner_id = winning_bid.user_id
                nft.on_auction = False
            
            self.session.commit()
            
            # Переводим звёзды создателю аукциона
            if auction.creator_id:
                creator = self.session.query(User).filter_by(id=auction.creator_id).first()
                if creator:
                    creator.balance += auction.current_price
                    self.session.commit()
            
            return {
                "winner_id": winning_bid.user_id,
                "amount": winning_bid.amount,
                "nft_id": auction.nft_id
            }
        else:
            # Нет ставок
            auction.status = "ended"
            self.session.commit()
            
            # Возвращаем NFT владельцу
            nft = self.session.query(NFT).filter_by(id=auction.nft_id).first()
            if nft:
                nft.on_auction = False
                self.session.commit()
            
            return {"status": "no_bids"}
    
    def get_active_auctions(self):
        """Получение активных аукционов"""
        return self.session.query(Auction).filter(
            Auction.status == "active",
            Auction.end_time > datetime.now()
        ).all()
    
    def get_auction_by_nft_number(self, number):
        """Поиск аукциона по номеру NFT"""
        nft = self.session.query(NFT).filter_by(collection_number=number).first()
        if not nft or not nft.on_auction:
            return None
        
        return self.session.query(Auction).filter_by(nft_id=nft.id).first()