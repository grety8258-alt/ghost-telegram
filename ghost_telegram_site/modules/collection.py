from database import Session, NFT
from config import config

class CollectionSystem:
    def __init__(self):
        self.session = Session()
    
    def get_special_numbers_info(self):
        """Информация о специальных номерах"""
        result = {}
        
        for number, info in config.SPECIAL_NUMBERS.items():
            # Проверяем, существует ли такой NFT
            nft = self.session.query(NFT).filter_by(collection_number=number).first()
            
            result[number] = {
                **info,
                "exists": nft is not None,
                "owner": nft.owner.username if nft and nft.owner else None,
                "on_auction": nft.on_auction if nft else False,
                "created_at": nft.created_at if nft else None
            }
        
        return result
    
    def get_owner_of_number(self, number):
        """Получение владельца номера"""
        nft = self.session.query(NFT).filter_by(collection_number=number).first()
        return nft.owner if nft else None
    
    def is_number_available(self, number):
        """Проверка доступности номера"""
        nft = self.session.query(NFT).filter_by(collection_number=number).first()
        return nft is None
    
    def get_top_collectors(self, limit=10):
        """Топ коллекционеров по количеству NFT"""
        from sqlalchemy import func
        
        result = self.session.query(
            NFT.owner_id,
            func.count(NFT.id).label('nft_count'),
            func.sum(
                func.case(
                    (NFT.collection_number.in_(config.SPECIAL_NUMBERS.keys()), 1),
                    else_=0
                )
            ).label('special_count')
        ).filter(
            NFT.owner_id.isnot(None)
        ).group_by(
            NFT.owner_id
        ).order_by(
            func.count(NFT.id).desc()
        ).limit(limit).all()
        
        return result