from Transaction import Transaction

class Income(Transaction):
    def get_value(self):
        return self.amount 