from Transaction import Transaction

class Expense(Transaction):
    CATEGORIES = ["Food", "Household expenses", "Leisure", "Transport", "Health", "Other"]
    
    def get_value(self):
        return -self.amount 