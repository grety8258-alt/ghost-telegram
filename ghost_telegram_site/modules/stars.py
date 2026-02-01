from database import Session, User, Transaction

class StarsSystem:
    def __init__(self):
        self.session = Session()
    
    def deposit(self, user_id, amount):
        """Пополнение баланса"""
        user = self.session.query(User).filter_by(id=user_id).first()
        
        if not user:
            return False, "Пользователь не найден"
        
        user.balance += amount
        
        # Записываем транзакцию
        transaction = Transaction(
            user_id=user_id,
            amount=amount,
            type="deposit",
            description=f"Пополнение баланса на {amount} ⭐"
        )
        self.session.add(transaction)
        self.session.commit()
        
        return True, f"Баланс пополнен на {amount} ⭐"
    
    def withdraw(self, user_id, amount):
        """Вывод звёзд"""
        user = self.session.query(User).filter_by(id=user_id).first()
        
        if not user:
            return False, "Пользователь не найден"
        
        if user.balance < amount:
            return False, "Недостаточно звёзд"
        
        user.balance -= amount
        
        transaction = Transaction(
            user_id=user_id,
            amount=-amount,
            type="withdraw",
            description=f"Вывод {amount} ⭐"
        )
        self.session.add(transaction)
        self.session.commit()
        
        return True, f"Выведено {amount} ⭐"
    
    def purchase(self, user_id, amount, item_name):
        """Покупка за звёзды"""
        user = self.session.query(User).filter_by(id=user_id).first()
        
        if not user:
            return False, "Пользователь не найден"
        
        if user.balance < amount:
            return False, "Недостаточно звёзд"
        
        user.balance -= amount
        
        transaction = Transaction(
            user_id=user_id,
            amount=-amount,
            type="purchase",
            description=f"Покупка: {item_name}"
        )
        self.session.add(transaction)
        self.session.commit()
        
        return True, f"Куплено: {item_name}"
    
    def get_balance(self, user_id):
        """Получение баланса"""
        user = self.session.query(User).filter_by(id=user_id).first()
        return user.balance if user else 0
    
    def get_transactions(self, user_id, limit=10):
        """Получение истории транзакций"""
        return self.session.query(Transaction).filter_by(
            user_id=user_id
        ).order_by(Transaction.timestamp.desc()).limit(limit).all()