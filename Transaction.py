from abc import ABC, abstractmethod

class Transaction(ABC):
    transaction_count = 0 

    def __init__(self, t_id, amount, date, category):
        self.t_id = t_id
        self.date = date
        self.category = category
        self.amount = amount 
        Transaction.transaction_count += 1

    @property
    def amount(self):
        return self.__amount

    @amount.setter
    def amount(self, value):
        val = float(value)
        if val < 0:
            raise ValueError("Amount must be a positive number.")
        self.__amount = val

    @abstractmethod
    def get_value(self):
        pass

    def __str__(self):
        return f"[{self.date}] {self.category} | {self.amount} ILS"